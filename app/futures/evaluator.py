import numpy as np
from typing import List, Dict, Any
from app.models.domain import SimulationSummary


def evaluate_simulation_results(
    repriced_scenarios: List[Dict[str, float]],
    initial_limit_price: float
) -> SimulationSummary:
    """
    Computes statistical execution metrics across 1,000 simulated scenarios.
    """
    total = len(repriced_scenarios)
    if total == 0:
        return SimulationSummary(
            total_scenarios=0,
            fill_rate_percent=0.0,
            avg_entry_price=initial_limit_price,
            missed_trade_rate_percent=100.0,
            avg_execution_friction=0.0,
            downside_var_95=0.0,
            robustness_score=0.0
        )

    filled_scenarios = [s for s in repriced_scenarios if s["simulated_spread_value"] <= initial_limit_price * 1.02]
    fill_rate = (len(filled_scenarios) / total) * 100.0
    missed_rate = 100.0 - fill_rate

    sim_values = np.array([s["simulated_spread_value"] for s in repriced_scenarios])
    avg_entry = float(np.mean(sim_values))
    avg_friction = max(0.0, avg_entry - initial_limit_price)

    var_95 = float(np.percentile(sim_values, 95))
    robustness = round((fill_rate / 100.0) * (1.0 - min(1.0, avg_friction / (initial_limit_price + 1e-5))), 2)

    return SimulationSummary(
        total_scenarios=total,
        fill_rate_percent=round(fill_rate, 1),
        avg_entry_price=round(avg_entry, 2),
        missed_trade_rate_percent=round(missed_rate, 1),
        avg_execution_friction=round(avg_friction, 2),
        downside_var_95=round(var_95, 2),
        robustness_score=max(0.10, min(1.0, robustness))
    )
