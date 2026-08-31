import logging
from typing import Dict, Any, List, Optional

from app.models.domain import OptionSpread
from app.agents.portfolio.capital_allocator import capital_allocator
from app.agents.portfolio.exposure_agent import exposure_agent
from app.services.alpaca_adapter import alpaca_adapter
from app.agents.graph import workflow
from app.config import settings

logger = logging.getLogger(__name__)


class PortfolioRiskAgent:
    """
    Primary Agent 5: Portfolio & Risk Agent.
    Supervises Capital Allocator (5A) and Exposure Agent (5B).
    Enforces non-negotiable deterministic risk caps and updates workflow state.
    """

    def __init__(self):
        self.name = "Portfolio & Risk Agent"

    async def audit_trade_risk(
        self,
        spread: OptionSpread,
        user_max_risk: float = settings.DEFAULT_USER_MAX_RISK
    ) -> Dict[str, Any]:
        logger.info("Portfolio Risk Agent auditing trade proposal for %s", spread.underlying_symbol)

        # Fetch active paper account & positions
        acct = alpaca_adapter.get_account_summary()
        positions = alpaca_adapter.get_positions()
        buying_power = acct.get("buying_power", 100000.0)

        # 1. Run Sub-Agent 5A (Capital Allocator)
        alloc = capital_allocator.allocate_position(
            max_loss_per_contract=spread.max_loss_per_contract,
            user_max_risk_dollars=user_max_risk,
            buying_power=buying_power
        )

        # 2. Run Sub-Agent 5B (Exposure Agent)
        exposure = exposure_agent.check_exposure_limits(
            ticker=spread.underlying_symbol,
            total_trade_max_loss=alloc["total_max_loss"],
            user_max_risk_dollars=user_max_risk,
            active_positions=positions
        )

        is_approved = alloc["is_valid"] and exposure["is_approved"]

        approval_result = {
            "is_approved": is_approved,
            "contracts": alloc["recommended_contracts"],
            "total_max_loss": alloc["total_max_loss"],
            "user_max_risk_limit": user_max_risk,
            "rejection_reasons": exposure["reasons"]
        }

        # Update LangGraph state
        next_status = "EXECUTION_ARENA" if is_approved else "REJECTED"
        msg = (
            f"Portfolio Risk Agent APPROVED trade: {alloc['recommended_contracts']} contract(s), "
            f"Total Max Loss ${alloc['total_max_loss']:.2f} <= Limit ${user_max_risk:.2f}."
            if is_approved else
            f"Portfolio Risk Agent REJECTED trade: {'; '.join(exposure['reasons'])}"
        )

        await workflow.update_state({
            "status": next_status,
            "risk_approval": approval_result,
            "log_message": msg
        }, agent_name=self.name)

        return approval_result


portfolio_risk_agent = PortfolioRiskAgent()
