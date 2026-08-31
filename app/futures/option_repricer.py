import numpy as np
from typing import List, Dict, Any


def reprice_spread_along_paths(
    initial_spot: float,
    initial_spread_value: float,
    delta: float,
    gamma: float,
    terminal_prices: List[float],
    spread_multipliers: List[float]
) -> List[Dict[str, float]]:
    """
    Reprices option spread value along generated asset price paths using Delta-Gamma expansion:
    Delta_V approx Delta * Delta_S + 0.5 * Gamma * (Delta_S)^2
    """
    results = []
    spot_arr = np.array(terminal_prices)
    mult_arr = np.array(spread_multipliers)

    delta_s = spot_arr - initial_spot
    delta_v = delta * delta_s + 0.5 * gamma * (delta_s ** 2)
    simulated_values = np.maximum(0.05, initial_spread_value + delta_v)

    for i in range(len(terminal_prices)):
        results.append({
            "scenario_index": i,
            "terminal_spot": round(float(spot_arr[i]), 2),
            "simulated_spread_value": round(float(simulated_values[i]), 2),
            "spread_multiplier": round(float(mult_arr[i]), 2)
        })

    return results
