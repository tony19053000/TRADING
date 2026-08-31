import logging
from typing import Dict, Any

from app.models.domain import OptionSpread

logger = logging.getLogger(__name__)


def simulate_naive_market_order(spread: OptionSpread) -> Dict[str, Any]:
    """
    Simulates Naive Trader Baseline: Immediate market-order execution at full ask price + max spread friction.
    """
    base_debit = spread.net_debit
    # Naive execution pays full ask + 5% spread friction
    naive_fill_price = round(base_debit * 1.05, 2)
    naive_friction = round(base_debit * 0.05, 2)

    return {
        "execution_type": "NAIVE_MARKET_ORDER",
        "fill_price": naive_fill_price,
        "execution_friction": naive_friction,
        "fill_time_seconds": 0.5,
        "fill_probability": 1.0,
        "is_counterfactual_baseline": True
    }
