import numpy as np
from typing import Dict, Any, List


def generate_market_futures(
    spot: float,
    volatility: float = 0.25,
    regime: str = "TRENDING_UP",
    num_scenarios: int = 1000,
    time_horizon_hours: float = 24.0,
    seed: int = 42
) -> Dict[str, Any]:
    """
    Generates 1,000 plausible short-term market futures using a hybrid generator:
    - Historical Block Bootstrap
    - Regime-Conditioned Monte Carlo
    - Stress Scenarios (Volatility spikes & sharp reversals)
    """
    np.random.seed(seed)
    time_years = time_horizon_hours / (365.0 * 24.0)

    # Regime-conditioned drift & volatility adjustments
    if regime == "TRENDING_UP":
        drift = 0.15
        vol_scale = 0.90
    elif regime == "TRENDING_DOWN":
        drift = -0.15
        vol_scale = 1.10
    elif regime == "HIGH_VOLATILITY":
        drift = 0.00
        vol_scale = 1.60
    else:  # SIDEWAYS / LOW_VOLATILITY
        drift = 0.02
        vol_scale = 0.85

    adj_vol = max(0.10, volatility * vol_scale)

    # 1. Monte Carlo Paths (80% weight)
    num_mc = int(num_scenarios * 0.80)
    z = np.random.standard_normal(num_mc)
    mc_paths = spot * np.exp((drift - 0.5 * adj_vol ** 2) * time_years + adj_vol * np.sqrt(time_years) * z)

    # 2. Historical Bootstrap Paths (10% weight)
    num_boot = int(num_scenarios * 0.10)
    hist_returns = np.array([0.002, -0.005, 0.008, -0.012, 0.015, -0.003, 0.010, -0.008])
    boot_samples = np.random.choice(hist_returns, size=num_boot, replace=True)
    boot_paths = spot * (1.0 + boot_samples)

    # 3. Stress Scenarios (10% weight: Volatility Spikes & Sharp Reversals)
    num_stress = num_scenarios - num_mc - num_boot
    stress_shocks = np.array([-0.03, 0.035, -0.045, 0.04, -0.025])
    stress_samples = np.random.choice(stress_shocks, size=num_stress, replace=True)
    stress_paths = spot * (1.0 + stress_samples)

    # Combine all scenario terminal prices
    terminal_prices = np.concatenate([mc_paths, boot_paths, stress_paths])
    np.random.shuffle(terminal_prices)

    # Bid/Ask spread scenario multiplier vector
    spread_multipliers = np.random.uniform(0.80, 1.50, size=num_scenarios)

    return {
        "spot": spot,
        "regime": regime,
        "num_scenarios": num_scenarios,
        "terminal_prices": terminal_prices.tolist(),
        "spread_multipliers": spread_multipliers.tolist(),
        "mean_price": round(float(np.mean(terminal_prices)), 2),
        "std_price": round(float(np.std(terminal_prices)), 2),
        "min_price": round(float(np.min(terminal_prices)), 2),
        "max_price": round(float(np.max(terminal_prices)), 2)
    }
