import pytest
import math
import numpy as np

from app.quant.options_math import black_scholes_price, black_scholes_greeks, calculate_spread_payoff
from app.quant.risk_engine import calculate_position_size
from app.futures.scenario_generator import generate_market_futures


def test_black_scholes_call_put_parity():
    spot = 100.0
    strike = 100.0
    time_years = 0.25
    rate = 0.05
    vol = 0.20

    call_px = black_scholes_price(spot, strike, time_years, rate, vol, option_type="call")
    put_px = black_scholes_price(spot, strike, time_years, rate, vol, option_type="put")

    # Call-Put Parity: C - P = S - K * exp(-r * T)
    parity_lhs = call_px - put_px
    parity_rhs = spot - strike * math.exp(-rate * time_years)

    assert abs(parity_lhs - parity_rhs) < 1e-3


def test_analytical_greeks_bounds():
    greeks = black_scholes_greeks(spot=100.0, strike=100.0, time_to_expiry_years=0.25, risk_free_rate=0.05, volatility=0.25, option_type="call")
    assert 0.0 < greeks["delta"] < 1.0
    assert greeks["gamma"] > 0.0
    assert greeks["theta"] < 0.0
    assert greeks["vega"] > 0.0


def test_vertical_spread_payoff_conservation():
    long_strike = 100.0
    short_strike = 105.0
    long_ask = 4.50
    short_bid = 2.50
    width = short_strike - long_strike

    payoff = calculate_spread_payoff("BULL_CALL_SPREAD", long_strike, short_strike, long_ask, short_bid)
    assert payoff["net_debit"] == 2.00
    assert payoff["max_loss_per_contract"] == 200.0
    assert payoff["max_profit_per_contract"] == 300.0
    assert (payoff["max_loss_per_contract"] + payoff["max_profit_per_contract"]) == width * 100.0


def test_monte_carlo_distribution_conservation():
    spot = 100.0
    scenarios = generate_market_futures(spot=spot, volatility=0.20, regime="SIDEWAYS", num_scenarios=1000, seed=42)
    prices = scenarios["terminal_prices"]

    mean_price = np.mean(prices)
    std_price = np.std(prices)

    # In SIDEWAYS regime (low drift), mean terminal spot should remain close to initial spot ($100 +/- 5)
    assert abs(mean_price - spot) < 5.0
    assert std_price > 0.0


def test_position_sizing_strict_risk_ceiling():
    user_max_risk = 500.0
    max_loss_per_contract = 150.0
    buying_power = 100000.0

    contracts = calculate_position_size(user_max_risk, max_loss_per_contract, buying_power)
    assert contracts == 3
    total_loss = contracts * max_loss_per_contract
    assert total_loss == 450.0
    assert total_loss <= user_max_risk
