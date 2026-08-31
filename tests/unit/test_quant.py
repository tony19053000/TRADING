import pytest
from app.quant.options_math import (
    black_scholes_price,
    black_scholes_greeks,
    calculate_spread_payoff
)
from app.quant.indicators import (
    calculate_returns,
    calculate_historical_volatility,
    calculate_rsi,
    calculate_moving_average_trend
)
from app.quant.risk_engine import (
    calculate_position_size,
    validate_trade_risk_limits
)


def test_black_scholes_pricing():
    # Standard ATM European Call Option Benchmark Test
    # S=100, K=100, T=1.0, r=0.05, sigma=0.20 -> BS Price approx 10.45
    call_price = black_scholes_price(100.0, 100.0, 1.0, 0.05, 0.20, "call")
    assert pytest.approx(call_price, abs=0.1) == 10.45

    # Standard ATM European Put Option Benchmark Test
    # S=100, K=100, T=1.0, r=0.05, sigma=0.20 -> BS Price approx 5.57
    put_price = black_scholes_price(100.0, 100.0, 1.0, 0.05, 0.20, "put")
    assert pytest.approx(put_price, abs=0.1) == 5.57


def test_black_scholes_greeks():
    greeks_call = black_scholes_greeks(100.0, 100.0, 1.0, 0.05, 0.20, "call")
    assert 0.50 <= greeks_call["delta"] <= 0.70
    assert greeks_call["gamma"] > 0
    assert greeks_call["vega"] > 0

    greeks_put = black_scholes_greeks(100.0, 100.0, 1.0, 0.05, 0.20, "put")
    assert -0.50 <= greeks_put["delta"] <= -0.30


def test_bull_call_spread_payoff():
    # Long Call strike 100 @ $4.50, Short Call strike 105 @ $2.00
    # Net Debit = $2.50 ($250 per contract)
    # Spread Width = $5.00
    # Max Profit = ($5.00 - $2.50) * 100 = $250
    # Break-Even = 100 + 2.50 = 102.50
    payoff = calculate_spread_payoff("BULL_CALL_SPREAD", 100.0, 105.0, 4.50, 2.00)
    assert payoff["net_debit"] == 2.50
    assert payoff["spread_width"] == 5.00
    assert payoff["max_loss_per_contract"] == 250.0
    assert payoff["max_profit_per_contract"] == 250.0
    assert payoff["break_even"] == 102.50
    assert payoff["reward_to_risk_ratio"] == 1.00


def test_quant_indicators():
    prices = [100.0, 102.0, 101.5, 103.0, 105.0, 104.0, 106.0, 108.0]
    rets = calculate_returns(prices)
    assert len(rets) == len(prices) - 1

    vol = calculate_historical_volatility(prices)
    assert vol > 0.0

    trend = calculate_moving_average_trend(prices, short_window=2, long_window=5)
    assert trend["trend"] in ["BULLISH", "BEARISH", "NEUTRAL"]


def test_position_sizing_and_risk_caps():
    # User max risk = $500. Spread max loss per contract = $250.
    # Allowed contracts = floor(500 / 250) = 2 contracts.
    size = calculate_position_size(
        user_max_risk_dollars=500.0,
        max_loss_per_contract_dollars=250.0,
        current_portfolio_buying_power=50000.0
    )
    assert size == 2

    # Validate trade approval within risk limit
    res_pass = validate_trade_risk_limits(
        proposed_max_loss=400.0,
        user_max_risk_dollars=500.0,
        active_positions_count=2
    )
    assert res_pass["is_approved"] is True

    # Validate trade rejection exceeding risk limit
    res_fail = validate_trade_risk_limits(
        proposed_max_loss=600.0,
        user_max_risk_dollars=500.0,
        active_positions_count=2
    )
    assert res_fail["is_approved"] is False
    assert len(res_fail["rejection_reasons"]) == 1
