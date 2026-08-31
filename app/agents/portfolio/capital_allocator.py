import logging
from typing import Dict, Any

from app.quant.risk_engine import calculate_position_size, settings

logger = logging.getLogger(__name__)


class CapitalAllocator:
    """
    Sub-Agent 5A: Capital Allocator.
    Determines exact trade contract count such that Max Loss <= User Max Risk Ceiling.
    Hard deterministic math strictly overrides LLM recommendations.
    """

    def allocate_position(
        self,
        max_loss_per_contract: float,
        user_max_risk_dollars: float = settings.DEFAULT_USER_MAX_RISK,
        buying_power: float = 100000.0
    ) -> Dict[str, Any]:
        contracts = calculate_position_size(
            user_max_risk_dollars=user_max_risk_dollars,
            max_loss_per_contract_dollars=max_loss_per_contract,
            current_portfolio_buying_power=buying_power
        )
        total_max_loss = round(contracts * max_loss_per_contract, 2)

        return {
            "recommended_contracts": contracts,
            "total_max_loss": total_max_loss,
            "max_risk_limit": user_max_risk_dollars,
            "is_valid": contracts >= 1 and total_max_loss <= user_max_risk_dollars
        }


capital_allocator = CapitalAllocator()
