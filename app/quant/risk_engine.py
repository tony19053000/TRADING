import math
from typing import Dict, Any, List, Optional
from app.config import settings


def calculate_position_size(
    user_max_risk_dollars: float,
    max_loss_per_contract_dollars: float,
    current_portfolio_buying_power: float
) -> int:
    """
    Computes exact allowed contract count for a trade such that:
    Trade Max Loss <= User Max Risk Ceiling.
    """
    if user_max_risk_dollars <= 0 or max_loss_per_contract_dollars <= 0:
        return 0

    # Contracts capped strictly by user risk allocation
    allowed_by_risk = math.floor(user_max_risk_dollars / max_loss_per_contract_dollars)

    # Secondary safety check against total buying power
    allowed_by_buying_power = math.floor(current_portfolio_buying_power / max_loss_per_contract_dollars)

    contracts = min(allowed_by_risk, allowed_by_buying_power)
    return max(1, contracts) if contracts >= 1 else 0


def validate_trade_risk_limits(
    proposed_max_loss: float,
    user_max_risk_dollars: float,
    active_positions_count: int,
    max_allowed_positions: int = 4
) -> Dict[str, Any]:
    """
    Hard-blocks any trade violating portfolio risk ceilings.
    """
    reasons = []

    if proposed_max_loss > user_max_risk_dollars:
        reasons.append(
            f"Trade max loss (${proposed_max_loss:.2f}) exceeds maximum allowed risk limit (${user_max_risk_dollars:.2f})."
        )

    if active_positions_count >= max_allowed_positions:
        reasons.append(
            f"Active open positions ({active_positions_count}) has reached maximum concurrent limit ({max_allowed_positions})."
        )

    is_approved = len(reasons) == 0

    return {
        "is_approved": is_approved,
        "rejection_reasons": reasons,
        "proposed_max_loss": proposed_max_loss,
        "user_max_risk": user_max_risk_dollars,
        "active_positions_count": active_positions_count
    }
