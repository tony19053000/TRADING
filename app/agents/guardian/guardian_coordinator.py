import logging
from typing import Dict, Any, Optional

from app.models.agent_schemas import GuardianOutput
from app.models.domain import GuardianActionType
from app.agents.guardian.order_guardian import order_guardian
from app.agents.guardian.thesis_guardian import thesis_guardian
from app.agents.guardian.position_guardian import position_guardian
from app.services.order_execution_service import order_execution_service
from app.agents.graph import workflow

logger = logging.getLogger(__name__)


class GuardianAgent:
    """
    Primary Agent 7: Guardian Agent.
    Supervises Order Guardian (7A), Thesis Guardian (7B), and Position Guardian (7C).
    Protects active pending orders and filled positions, performing dynamic repricing/cancels when thesis decays.
    """

    def __init__(self):
        self.name = "Guardian Agent"

    async def run_guardian_check(
        self,
        order_id: Optional[str] = None,
        symbol: str = "NVDA",
        current_limit_price: float = 2.50,
        max_acceptable_price: float = 2.60,
        elapsed_seconds: int = 15,
        spot_price: float = 125.50,
        direction: str = "BULLISH",
        invalidation_price: Optional[float] = None
    ) -> GuardianOutput:
        logger.info("Guardian Agent evaluating active order/thesis state for %s", symbol)

        # Derive the thesis invalidation level from the real spot when the caller does
        # not supply one. A symmetric 4% band is used: a bullish thesis breaks on a
        # move down through spot * 0.96, a bearish thesis on a move up through spot * 1.04.
        if invalidation_price is None:
            invalidation_price = spot_price * (0.96 if direction == "BULLISH" else 1.04)

        # 1. Run Sub-Agent 7B (Thesis Guardian)
        thesis_out = thesis_guardian.audit_trade_thesis(
            symbol=symbol,
            initial_direction=direction,
            current_price=spot_price,
            invalidation_price=invalidation_price
        )

        if thesis_out.action in [GuardianActionType.CANCEL, GuardianActionType.EXIT]:
            if order_id:
                order_execution_service.cancel_order(order_id)
            await workflow.update_state({
                "status": "CANCELLED",
                "guardian_status": thesis_out.model_dump(),
                "log_message": f"Guardian CANCELLED order {order_id}: {thesis_out.reasoning}"
            }, agent_name=self.name)
            return thesis_out

        # 2. Run Sub-Agent 7A (Order Guardian) if pending order exists
        if order_id:
            order_out = order_guardian.inspect_unfilled_order(
                order_id=order_id,
                current_limit_price=current_limit_price,
                max_acceptable_price=max_acceptable_price,
                elapsed_seconds=elapsed_seconds
            )

            if order_out.action == GuardianActionType.REPRICE and order_out.new_limit_price:
                order_execution_service.reprice_order(order_id, order_out.new_limit_price)
                await workflow.update_state({
                    "status": "EXECUTING",
                    "guardian_status": order_out.model_dump(),
                    "log_message": f"Guardian REPRICED order {order_id} to ${order_out.new_limit_price:.2f}"
                }, agent_name=self.name)
            elif order_out.action == GuardianActionType.CANCEL:
                order_execution_service.cancel_order(order_id)
                await workflow.update_state({
                    "status": "CANCELLED",
                    "guardian_status": order_out.model_dump(),
                    "log_message": f"Guardian CANCELLED order {order_id} past timeout"
                }, agent_name=self.name)

            return order_out

        # 3. Default Hold
        hold_out = GuardianOutput(
            action=GuardianActionType.HOLD,
            reasoning=f"Guardian actively monitoring {symbol}. All boundaries safe.",
            urgency_level="LOW"
        )
        await workflow.update_state({
            "guardian_status": hold_out.model_dump(),
            "log_message": f"Guardian active hold on {symbol}."
        }, agent_name=self.name)

        return hold_out


guardian_agent = GuardianAgent()
