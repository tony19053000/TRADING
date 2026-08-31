import logging
from typing import Dict, Any, List

from app.quant.risk_engine import validate_trade_risk_limits

logger = logging.getLogger(__name__)


class ExposureAgent:
    """
    Sub-Agent 5B: Exposure Agent.
    Audits portfolio concentration, ticker duplication, active positions ceiling, and drawdown limits.
    """

    def check_exposure_limits(
        self,
        ticker: str,
        total_trade_max_loss: float,
        user_max_risk_dollars: float,
        active_positions: List[Dict[str, Any]],
        max_allowed_positions: int = 4
    ) -> Dict[str, Any]:
        # Ticker duplication check
        existing_tickers = [p.get("symbol", "") for p in active_positions]
        duplicate = any(ticker in sym for sym in existing_tickers)

        # Baseline quantitative risk ceiling validation
        risk_check = validate_trade_risk_limits(
            proposed_max_loss=total_trade_max_loss,
            user_max_risk_dollars=user_max_risk_dollars,
            active_positions_count=len(active_positions),
            max_allowed_positions=max_allowed_positions
        )

        reasons = list(risk_check["rejection_reasons"])
        if duplicate:
            reasons.append(f"Existing position on {ticker} already active in portfolio.")

        is_approved = risk_check["is_approved"] and not duplicate

        return {
            "is_approved": is_approved,
            "reasons": reasons,
            "duplicate_ticker": duplicate,
            "active_positions_count": len(active_positions)
        }


exposure_agent = ExposureAgent()
