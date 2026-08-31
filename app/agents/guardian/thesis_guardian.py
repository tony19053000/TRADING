import logging
from typing import Dict, Any, List

from app.models.domain import GuardianActionType
from app.models.agent_schemas import GuardianOutput

logger = logging.getLogger(__name__)


class ThesisGuardian:
    """
    Sub-Agent 7B: Thesis Guardian.
    Continuously audits market conditions; cancels pending orders or exits position if thesis invalidates.
    """

    def audit_trade_thesis(
        self,
        symbol: str,
        initial_direction: str,
        current_price: float,
        invalidation_price: float
    ) -> GuardianOutput:
        thesis_invalidated = (
            (initial_direction == "BULLISH" and current_price < invalidation_price) or
            (initial_direction == "BEARISH" and current_price > invalidation_price)
        )

        if thesis_invalidated:
            return GuardianOutput(
                action=GuardianActionType.CANCEL,
                reasoning=f"CRITICAL: Thesis invalidated for {symbol}. Spot price ${current_price:.2f} breached trigger level ${invalidation_price:.2f}.",
                urgency_level="IMMEDIATE"
            )

        return GuardianOutput(
            action=GuardianActionType.HOLD,
            reasoning=f"Thesis intact for {symbol}. Spot price ${current_price:.2f} holding above invalidation target.",
            urgency_level="LOW"
        )


thesis_guardian = ThesisGuardian()
