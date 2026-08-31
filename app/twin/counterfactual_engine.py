import logging
from typing import Dict, Any

from app.models.domain import OptionSpread, ExecutionProposal, DigitalTwinComparison
from app.twin.naive_baseline import simulate_naive_market_order

logger = logging.getLogger(__name__)


def run_counterfactual_benchmark(
    spread: OptionSpread,
    edgekeeper_plan: ExecutionProposal
) -> DigitalTwinComparison:
    """
    Compares EdgeKeeper execution results against Naive Market Order baseline across identical order context.
    Calculates Edge Preserved ($), Execution Alpha (bps), and Slippage Reduction (%).
    """
    naive_result = simulate_naive_market_order(spread)

    ek_fill_price = edgekeeper_plan.initial_limit_price
    naive_fill_price = naive_result["fill_price"]

    # Savings per contract = (Naive Fill Price - EdgeKeeper Fill Price) * 100
    edge_preserved_dollars = max(0.0, round((naive_fill_price - ek_fill_price) * 100.0, 2))
    execution_alpha_bps = round(((naive_fill_price - ek_fill_price) / naive_fill_price) * 10000.0, 1)

    slippage_reduction_pct = round(
        ((naive_result["execution_friction"] - (edgekeeper_plan.expected_execution_friction / 100.0)) /
         max(0.01, naive_result["execution_friction"])) * 100.0, 1
    )

    return DigitalTwinComparison(
        edgekeeper_fill_price=ek_fill_price,
        naive_baseline_fill_price=naive_fill_price,
        edge_preserved_dollars=edge_preserved_dollars,
        execution_alpha_bps=execution_alpha_bps,
        slippage_reduction_percent=max(0.0, min(100.0, slippage_reduction_pct)),
        summary_verdict=(
            f"EdgeKeeper saved ${edge_preserved_dollars:.2f} per contract "
            f"({execution_alpha_bps:.0f} bps execution alpha) versus naive market order execution."
        )
    )
