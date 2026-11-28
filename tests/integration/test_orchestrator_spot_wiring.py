"""Regression tests proving the REAL spot price and the candidate's REAL market
regime are threaded from app/agents/orchestrator.py into the Execution Arena
and the Guardian, instead of the 125.50 / "TRENDING_UP" defaults.

Also covers the documented fallback: if Alpaca returns no bar (or raises), the
orchestrator falls back to 125.50 and does not crash.

Hermetic: alpaca_adapter.get_latest_bars is mocked; no network.
"""
import contextlib
from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

import app.agents.orchestrator as orch_mod
from app.agents.graph import workflow
from app.agents.orchestrator import orchestrator_agent
from app.models.domain import (
    CouncilDecisionType,
    ExecutionProposal,
    ExecutionSpecialistType,
    OpportunityCandidate,
    OpportunityDebate,
    OptionContract,
    OptionSpread,
    SignalDirection,
    StrategyType,
)
from tests.integration.conftest import _no_sleep

REAL_SPOT = 987.65
REAL_REGIME = "HIGH_VOLATILITY"
DEFAULT_SPOT = 125.50


def _candidate(ticker="NVDA", direction=SignalDirection.BEARISH,
               regime=REAL_REGIME) -> OpportunityCandidate:
    return OpportunityCandidate(
        id=f"OPP-{ticker}-1", ticker=ticker, direction=direction,
        confidence_score=0.82, opportunity_strength="STRONG", market_regime=regime,
        price_evidence=["mocked"], news_evidence=["mocked"],
        timestamp=datetime.now(timezone.utc).isoformat(),
    )


def _debate(cand) -> OpportunityDebate:
    return OpportunityDebate(
        opportunity_id=cand.id, bull_case="b", bull_confidence=0.8,
        critic_case="c", critic_risk_level="MEDIUM",
        judge_decision=CouncilDecisionType.APPROVE,
        judge_reasoning="approved", invalidation_conditions=[],
    )


def _spread(underlying="NVDA") -> OptionSpread:
    def c(sym, strike):
        return OptionContract(
            symbol=sym, underlying_symbol=underlying, expiration_date="2026-09-18",
            strike_price=strike, option_type="put", bid=2.40, ask=2.60, mid=2.50,
            volume=500, open_interest=1000, delta=-0.55, gamma=0.04,
        )
    return OptionSpread(
        strategy_type=StrategyType.BEAR_PUT_SPREAD, underlying_symbol=underlying,
        expiration_date="2026-09-18",
        long_contract=c(f"{underlying}260918P00130000", 130.0),
        short_contract=c(f"{underlying}260918P00120000", 120.0),
        spread_width=10.0, net_debit=2.50, max_loss_per_contract=250.0,
        max_profit_per_contract=750.0, break_even=127.50, reward_to_risk_ratio=3.0,
    )


def _plan() -> ExecutionProposal:
    return ExecutionProposal(
        specialist_type=ExecutionSpecialistType.ADAPTIVE, strategy_name="Adaptive",
        initial_limit_price=2.47, max_acceptable_price=2.60,
        repricing_logic="step", waiting_interval_sec=10,
        cancellation_condition="60s", expected_fill_probability=0.9,
        expected_execution_friction=12.0, rationale="mocked",
    )


@contextlib.contextmanager
def harness(candidate, bars_mock):
    order_service = MagicMock()
    order_service.submit_paper_options_order.return_value = {
        "order_id": "MOCK-ORDER-1", "status": "ACCEPTED", "is_simulated": True,
    }
    arena = AsyncMock(return_value={"winning_proposal": _plan().model_dump()})
    guardian = AsyncMock()

    with contextlib.ExitStack() as stack:
        p = stack.enter_context
        p(patch("asyncio.sleep", new=_no_sleep))
        p(patch.object(orch_mod.market_intelligence_agent, "scan_watchlist",
                       AsyncMock(return_value=[candidate])))
        p(patch.object(orch_mod.opportunity_council_agent, "evaluate_candidate",
                       AsyncMock(return_value=_debate(candidate))))
        p(patch.object(orch_mod.options_strategist_agent, "construct_strategy",
                       AsyncMock(return_value=_spread(candidate.ticker))))
        p(patch.object(orch_mod.portfolio_risk_agent, "audit_trade_risk",
                       AsyncMock(return_value={"is_approved": True, "contracts": 2,
                                               "rejection_reasons": []})))
        p(patch.object(orch_mod.execution_arena_agent, "run_execution_competition", arena))
        p(patch.object(orch_mod, "order_execution_service", order_service))
        p(patch.object(orch_mod.guardian_agent, "run_guardian_check", guardian))
        p(patch.object(orch_mod.evaluator_agent, "evaluate_trade_outcome", AsyncMock()))
        p(patch.object(orch_mod.alpaca_adapter, "get_latest_bars", bars_mock))
        yield {"arena": arena, "guardian": guardian, "order_service": order_service}


@pytest.mark.asyncio
async def test_real_spot_and_regime_reach_the_execution_arena():
    cand = _candidate(regime=REAL_REGIME)
    bars = MagicMock(return_value={"NVDA": {"symbol": "NVDA", "close": REAL_SPOT}})

    with harness(cand, bars) as mocks:
        state = await orchestrator_agent.execute_full_autonomous_cycle(
            watchlist_symbols=["NVDA"], max_risk=500.0
        )

    assert state["status"] == "COMPLETED"
    bars.assert_called_once_with(["NVDA"])

    kwargs = mocks["arena"].await_args.kwargs
    assert kwargs["spot_price"] == REAL_SPOT, (
        f"arena received spot {kwargs['spot_price']}, expected {REAL_SPOT}"
    )
    assert kwargs["spot_price"] != DEFAULT_SPOT
    assert kwargs["regime"] == REAL_REGIME
    assert kwargs["regime"] != "TRENDING_UP"


@pytest.mark.asyncio
async def test_real_spot_and_direction_reach_the_guardian():
    cand = _candidate(direction=SignalDirection.BEARISH)
    bars = MagicMock(return_value={"NVDA": {"symbol": "NVDA", "close": REAL_SPOT}})

    with harness(cand, bars) as mocks:
        await orchestrator_agent.execute_full_autonomous_cycle(
            watchlist_symbols=["NVDA"], max_risk=500.0
        )

    kwargs = mocks["guardian"].await_args.kwargs
    assert kwargs["spot_price"] == REAL_SPOT
    assert kwargs["direction"] == "BEARISH"
    assert kwargs["symbol"] == "NVDA"
    assert kwargs["order_id"] == "MOCK-ORDER-1"


@pytest.mark.asyncio
async def test_spot_falls_back_when_alpaca_raises():
    cand = _candidate()
    bars = MagicMock(side_effect=RuntimeError("alpaca data feed down"))

    with harness(cand, bars) as mocks:
        state = await orchestrator_agent.execute_full_autonomous_cycle(
            watchlist_symbols=["NVDA"], max_risk=500.0
        )

    assert state["status"] == "COMPLETED", "orchestrator crashed on a data-feed error"
    assert mocks["arena"].await_args.kwargs["spot_price"] == DEFAULT_SPOT
    assert mocks["guardian"].await_args.kwargs["spot_price"] == DEFAULT_SPOT


@pytest.mark.asyncio
async def test_spot_falls_back_when_no_bar_is_returned():
    cand = _candidate()
    bars = MagicMock(return_value={})

    with harness(cand, bars) as mocks:
        state = await orchestrator_agent.execute_full_autonomous_cycle(
            watchlist_symbols=["NVDA"], max_risk=500.0
        )

    assert state["status"] == "COMPLETED"
    assert mocks["arena"].await_args.kwargs["spot_price"] == DEFAULT_SPOT


@pytest.mark.asyncio
async def test_spot_falls_back_when_bar_has_no_close():
    cand = _candidate()
    bars = MagicMock(return_value={"NVDA": {"symbol": "NVDA"}})

    with harness(cand, bars) as mocks:
        state = await orchestrator_agent.execute_full_autonomous_cycle(
            watchlist_symbols=["NVDA"], max_risk=500.0
        )

    assert state["status"] == "COMPLETED"
    assert mocks["arena"].await_args.kwargs["spot_price"] == DEFAULT_SPOT


@pytest.mark.asyncio
async def test_spot_is_coerced_to_float():
    cand = _candidate()
    bars = MagicMock(return_value={"NVDA": {"symbol": "NVDA", "close": "412.75"}})

    with harness(cand, bars) as mocks:
        await orchestrator_agent.execute_full_autonomous_cycle(
            watchlist_symbols=["NVDA"], max_risk=500.0
        )

    spot = mocks["arena"].await_args.kwargs["spot_price"]
    assert isinstance(spot, float)
    assert spot == pytest.approx(412.75)
