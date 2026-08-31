import logging
from typing import Dict, Any

from app.models.domain import GuardianActionType
from app.models.agent_schemas import GuardianOutput

logger = logging.getLogger(__name__)


class OrderGuardian:
    """
    Sub-Agent 7A: Order Guardian.
    Monitors unfilled limit orders against elapsed time and bid/ask movement.
    Decides: WAIT, REPRICE, CANCEL without exceeding hard execution bounds.
    """

    def inspect_unfilled_order(
        self,
        order_id: str,
        current_limit_price: float,
        max_acceptable_price: float,
        elapsed_seconds: int = 15,
        reprice_step: float = 0.02
    ) -> GuardianOutput:
        if elapsed_seconds > 60:
            return GuardianOutput(
                action=GuardianActionType.CANCEL,
                reasoning=f"Order {order_id} remained unfilled past maximum timeout threshold (60s).",
                urgency_level="IMMEDIATE"
            )

        new_price = round(current_limit_price + reprice_step, 2)
        if new_price <= max_acceptable_price and elapsed_seconds >= 10:
            return GuardianOutput(
                action=GuardianActionType.REPRICE,
                reasoning=f"Order {order_id} active for {elapsed_seconds}s. Repricing to ${new_price:.2f} to secure fill.",
                new_limit_price=new_price,
                urgency_level="NORMAL"
            )

        return GuardianOutput(
            action=GuardianActionType.WAIT,
            reasoning=f"Order {order_id} within acceptable limit parameters. Continuing order book placement.",
            urgency_level="LOW"
        )


order_guardian = OrderGuardian()
