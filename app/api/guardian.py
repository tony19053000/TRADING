from typing import Optional
from fastapi import APIRouter
from pydantic import BaseModel

from app.agents.guardian.guardian_coordinator import guardian_agent
from app.models.agent_schemas import GuardianOutput

router = APIRouter(prefix="/api/guardian", tags=["Guardian Agent"])


class GuardianMonitorRequest(BaseModel):
    order_id: Optional[str] = None
    symbol: str = "NVDA"
    current_limit_price: float = 2.50
    max_acceptable_price: float = 2.60
    elapsed_seconds: int = 15
    spot_price: float = 125.50
    invalidation_price: float = 120.00


@router.post("/monitor", response_model=GuardianOutput)
async def monitor_guardian_endpoint(req: GuardianMonitorRequest):
    """Triggers Guardian Agent inspection cycle for active orders or positions."""
    res = await guardian_agent.run_guardian_check(
        order_id=req.order_id,
        symbol=req.symbol,
        current_limit_price=req.current_limit_price,
        max_acceptable_price=req.max_acceptable_price,
        elapsed_seconds=req.elapsed_seconds,
        spot_price=req.spot_price,
        invalidation_price=req.invalidation_price
    )
    return res
