import logging
from typing import Dict, Any

from app.models.domain import GuardianActionType
from app.models.agent_schemas import GuardianOutput

logger = logging.getLogger(__name__)


class PositionGuardian:
    """
    Sub-Agent 7C: Position Guardian.
    Monitors active filled positions. Decides: HOLD, REDUCE, TAKE_PROFIT, CUT_LOSS, EXIT.
    """

    def monitor_filled_position(
        self,
        symbol: str,
        unrealized_pl: float,
        cost_basis: float,
        target_profit_pct: float = 0.50,
        stop_loss_pct: float = 0.40
    ) -> GuardianOutput:
        pl_pct = (unrealized_pl / cost_basis) if cost_basis > 0 else 0.0

        if pl_pct >= target_profit_pct:
            return GuardianOutput(
                action=GuardianActionType.TAKE_PROFIT,
                reasoning=f"Take profit target reached on {symbol}: +{pl_pct*100:.1f}% return (${unrealized_pl:.2f}).",
                urgency_level="IMMEDIATE"
            )
        elif pl_pct <= -stop_loss_pct:
            return GuardianOutput(
                action=GuardianActionType.CUT_LOSS,
                reasoning=f"Stop loss trigger breached on {symbol}: {pl_pct*100:.1f}% return (${unrealized_pl:.2f}). Exiting to preserve capital.",
                urgency_level="IMMEDIATE"
            )

        return GuardianOutput(
            action=GuardianActionType.HOLD,
            reasoning=f"Position on {symbol} performing normally ({pl_pct*100:.1f}% PnL). Maintaining active hold.",
            urgency_level="LOW"
        )


position_guardian = PositionGuardian()
