import math
from typing import Dict, Any, Tuple
from scipy.stats import norm


def black_scholes_price(
    spot: float,
    strike: float,
    time_to_expiry_years: float,
    risk_free_rate: float,
    volatility: float,
    option_type: str = "call"
) -> float:
    """
    Computes analytical Black-Scholes European option price.
    """
    if time_to_expiry_years <= 0 or volatility <= 0 or spot <= 0 or strike <= 0:
        if option_type.lower() == "call":
            return max(0.0, spot - strike)
        else:
            return max(0.0, strike - spot)

    d1 = (math.log(spot / strike) + (risk_free_rate + 0.5 * volatility ** 2) * time_to_expiry_years) / (
        volatility * math.sqrt(time_to_expiry_years)
    )
    d2 = d1 - volatility * math.sqrt(time_to_expiry_years)

    if option_type.lower() == "call":
        price = spot * norm.cdf(d1) - strike * math.exp(-risk_free_rate * time_to_expiry_years) * norm.cdf(d2)
    else:
        price = strike * math.exp(-risk_free_rate * time_to_expiry_years) * norm.cdf(-d2) - spot * norm.cdf(-d1)

    return max(0.0, price)


def black_scholes_greeks(
    spot: float,
    strike: float,
    time_to_expiry_years: float,
    risk_free_rate: float,
    volatility: float,
    option_type: str = "call"
) -> Dict[str, float]:
    """
    Computes analytical Black-Scholes Greeks: Delta, Gamma, Theta, Vega, Rho.
    """
    if time_to_expiry_years <= 0 or volatility <= 0 or spot <= 0 or strike <= 0:
        return {"delta": 0.0, "gamma": 0.0, "theta": 0.0, "vega": 0.0, "rho": 0.0}

    sqrt_t = math.sqrt(time_to_expiry_years)
    d1 = (math.log(spot / strike) + (risk_free_rate + 0.5 * volatility ** 2) * time_to_expiry_years) / (
        volatility * sqrt_t
    )
    d2 = d1 - volatility * sqrt_t

    pdf_d1 = norm.pdf(d1)
    cdf_d1 = norm.cdf(d1)
    cdf_d2 = norm.cdf(d2)

    # Gamma is identical for Call and Put
    gamma = pdf_d1 / (spot * volatility * sqrt_t)
    # Vega is identical for Call and Put (expressed per 1% vol change / 100)
    vega = (spot * pdf_d1 * sqrt_t) / 100.0

    if option_type.lower() == "call":
        delta = cdf_d1
        theta = (
            -(spot * pdf_d1 * volatility) / (2 * sqrt_t)
            - risk_free_rate * strike * math.exp(-risk_free_rate * time_to_expiry_years) * cdf_d2
        ) / 365.0
        rho = (strike * time_to_expiry_years * math.exp(-risk_free_rate * time_to_expiry_years) * cdf_d2) / 100.0
    else:
        delta = cdf_d1 - 1.0
        theta = (
            -(spot * pdf_d1 * volatility) / (2 * sqrt_t)
            + risk_free_rate * strike * math.exp(-risk_free_rate * time_to_expiry_years) * norm.cdf(-d2)
        ) / 365.0
        rho = (-strike * time_to_expiry_years * math.exp(-risk_free_rate * time_to_expiry_years) * norm.cdf(-d2)) / 100.0

    return {
        "delta": round(delta, 4),
        "gamma": round(gamma, 4),
        "theta": round(theta, 4),
        "vega": round(vega, 4),
        "rho": round(rho, 4)
    }


def calculate_spread_payoff(
    strategy_type: str,
    long_strike: float,
    short_strike: float,
    long_ask: float,
    short_bid: float
) -> Dict[str, float]:
    """
    Computes exact payoff parameters for Vertical Options Spreads.
    Supports BULL_CALL_SPREAD and BEAR_PUT_SPREAD.
    """
    net_debit = round(long_ask - short_bid, 2)
    spread_width = abs(short_strike - long_strike)

    if strategy_type == "BULL_CALL_SPREAD":
        max_loss_per_contract = round(net_debit * 100.0, 2)
        max_profit_per_contract = round((spread_width - net_debit) * 100.0, 2)
        break_even = round(long_strike + net_debit, 2)
    elif strategy_type == "BEAR_PUT_SPREAD":
        max_loss_per_contract = round(net_debit * 100.0, 2)
        max_profit_per_contract = round((spread_width - net_debit) * 100.0, 2)
        break_even = round(long_strike - net_debit, 2)
    else:
        raise ValueError(f"Unsupported strategy type '{strategy_type}'")

    reward_to_risk = (
        round(max_profit_per_contract / max_loss_per_contract, 2)
        if max_loss_per_contract > 0 else 0.0
    )

    return {
        "net_debit": net_debit,
        "spread_width": spread_width,
        "max_loss_per_contract": max_loss_per_contract,
        "max_profit_per_contract": max_profit_per_contract,
        "break_even": break_even,
        "reward_to_risk_ratio": reward_to_risk
    }
