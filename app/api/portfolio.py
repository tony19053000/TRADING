from fastapi import APIRouter
from pydantic import BaseModel

from app.models.domain import OptionSpread
from app.agents.portfolio.portfolio_coordinator import portfolio_risk_agent
from app.config import settings

router = APIRouter(prefix="/api/portfolio", tags=["Portfolio & Risk"])


class RiskAuditRequest(BaseModel):
    spread: OptionSpread
    user_max_risk: float = settings.DEFAULT_USER_MAX_RISK


@router.post("/audit-risk")
async def audit_risk_endpoint(req: RiskAuditRequest):
    """Audits proposed option spread against portfolio risk ceilings and active positions."""
    res = await portfolio_risk_agent.audit_trade_risk(req.spread, req.user_max_risk)
    return res
