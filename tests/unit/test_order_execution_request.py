"""Regression tests for app/services/order_execution_service.py.

The service now builds a real Alpaca multi-leg (MLEG) LimitOrderRequest instead
of always returning a synthetic record. These tests assert on the REQUEST OBJECT
that WOULD be submitted.

SAFETY: alpaca_adapter._trading_client is mocked in every test here. No order
ever reaches Alpaca.
"""
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

from app.models.domain import (
    ExecutionProposal,
    ExecutionSpecialistType,
    OptionContract,
    OptionSpread,
    StrategyType,
)
from app.services.alpaca_adapter import alpaca_adapter
from app.services.order_execution_service import order_execution_service

LONG_SYMBOL = "NVDA260918C00120000"
SHORT_SYMBOL = "NVDA260918C00130000"


def _contract(symbol: str, strike: float) -> OptionContract:
    return OptionContract(
        symbol=symbol,
        underlying_symbol="NVDA",
        expiration_date="2026-09-18",
        strike_price=strike,
        option_type="call",
        bid=2.40,
        ask=2.60,
        mid=2.50,
        volume=500,
        open_interest=1000,
        delta=0.55,
        gamma=0.04,
    )


def _spread() -> OptionSpread:
    return OptionSpread(
        strategy_type=StrategyType.BULL_CALL_SPREAD,
        underlying_symbol="NVDA",
        expiration_date="2026-09-18",
        long_contract=_contract(LONG_SYMBOL, 120.0),
        short_contract=_contract(SHORT_SYMBOL, 130.0),
        spread_width=10.0,
        net_debit=2.50,
        max_loss_per_contract=250.0,
        max_profit_per_contract=750.0,
        break_even=122.50,
        reward_to_risk_ratio=3.0,
    )


def _plan() -> ExecutionProposal:
    return ExecutionProposal(
        specialist_type=ExecutionSpecialistType.ADAPTIVE,
        strategy_name="Adaptive Ladder",
        initial_limit_price=2.47,
        max_acceptable_price=2.60,
        repricing_logic="step 0.02 every 10s",
        waiting_interval_sec=10,
        cancellation_condition="cancel after 60s",
        expected_fill_probability=0.92,
        expected_execution_friction=12.0,
        rationale="mocked plan",
    )


@pytest.fixture
def mock_trading_client():
    """Replaces the live Alpaca trading client with a mock for the whole test."""
    client = MagicMock()
    with patch.object(alpaca_adapter, "_trading_client", client):
        yield client


def test_submitted_request_is_a_multileg_limit_order(mock_trading_client):
    from alpaca.trading.enums import OrderClass, OrderSide, TimeInForce
    from alpaca.trading.requests import LimitOrderRequest

    mock_trading_client.submit_order.return_value = SimpleNamespace(
        id="fdc4b1ba-0000-4a1a-9f6f-000000000001",
        status=SimpleNamespace(value="accepted"),
    )

    order_execution_service.submit_paper_options_order(
        spread=_spread(), execution_plan=_plan(), contracts_count=3
    )

    mock_trading_client.submit_order.assert_called_once()
    req = mock_trading_client.submit_order.call_args.args[0]

    assert isinstance(req, LimitOrderRequest)
    assert req.order_class == OrderClass.MLEG
    assert req.qty == 3
    assert float(req.limit_price) == pytest.approx(2.47)
    assert req.time_in_force == TimeInForce.DAY

    assert len(req.legs) == 2
    long_leg, short_leg = req.legs
    assert long_leg.symbol == LONG_SYMBOL
    assert long_leg.side == OrderSide.BUY
    assert long_leg.ratio_qty == 1
    assert short_leg.symbol == SHORT_SYMBOL
    assert short_leg.side == OrderSide.SELL
    assert short_leg.ratio_qty == 1


def test_qty_tracks_the_risk_engine_contract_count(mock_trading_client):
    mock_trading_client.submit_order.return_value = SimpleNamespace(
        id="order-1", status=SimpleNamespace(value="accepted")
    )

    for count in (1, 4, 11):
        mock_trading_client.submit_order.reset_mock()
        result = order_execution_service.submit_paper_options_order(
            spread=_spread(), execution_plan=_plan(), contracts_count=count
        )
        req = mock_trading_client.submit_order.call_args.args[0]
        assert req.qty == count
        assert result["contracts"] == count


def test_success_path_returns_real_broker_id_and_status(mock_trading_client):
    mock_trading_client.submit_order.return_value = SimpleNamespace(
        id="fdc4b1ba-1234-4a1a-9f6f-abcdefabcdef",
        status=SimpleNamespace(value="accepted"),
    )

    result = order_execution_service.submit_paper_options_order(
        spread=_spread(), execution_plan=_plan(), contracts_count=2
    )

    assert result["order_id"] == "fdc4b1ba-1234-4a1a-9f6f-abcdefabcdef"
    assert not result["order_id"].startswith("ALP-PAPER-")
    assert result["status"] == "ACCEPTED"
    assert result["is_simulated"] is False
    assert result["is_paper"] is True
    assert result["limit_price"] == pytest.approx(2.47)
    assert [leg["symbol"] for leg in result["legs"]] == [LONG_SYMBOL, SHORT_SYMBOL]
    assert [leg["side"] for leg in result["legs"]] == ["buy", "sell"]


def test_broker_failure_falls_back_to_synthetic_paper_record(mock_trading_client):
    mock_trading_client.submit_order.side_effect = RuntimeError("alpaca 403 forbidden")

    result = order_execution_service.submit_paper_options_order(
        spread=_spread(), execution_plan=_plan(), contracts_count=2
    )

    mock_trading_client.submit_order.assert_called_once()
    assert result["order_id"].startswith("ALP-PAPER-")
    assert result["is_simulated"] is True
    assert result["is_paper"] is True
    assert result["status"] == "ACCEPTED"
    assert result["contracts"] == 2


def test_unconfigured_client_never_touches_the_network():
    with patch.object(alpaca_adapter, "_trading_client", None):
        result = order_execution_service.submit_paper_options_order(
            spread=_spread(), execution_plan=_plan(), contracts_count=1
        )

    assert result["order_id"].startswith("ALP-PAPER-")
    assert result["is_simulated"] is True


def test_bear_put_spread_legs_use_the_put_symbols(mock_trading_client):
    from alpaca.trading.enums import OrderSide

    mock_trading_client.submit_order.return_value = SimpleNamespace(
        id="order-put", status=SimpleNamespace(value="new")
    )

    spread = _spread()
    spread.strategy_type = StrategyType.BEAR_PUT_SPREAD
    spread.long_contract = _contract("NVDA260918P00130000", 130.0)
    spread.short_contract = _contract("NVDA260918P00120000", 120.0)

    result = order_execution_service.submit_paper_options_order(
        spread=spread, execution_plan=_plan(), contracts_count=1
    )

    req = mock_trading_client.submit_order.call_args.args[0]
    assert req.legs[0].symbol == "NVDA260918P00130000"
    assert req.legs[0].side == OrderSide.BUY
    assert req.legs[1].symbol == "NVDA260918P00120000"
    assert req.legs[1].side == OrderSide.SELL
    assert result["status"] == "NEW"
