from fastapi import APIRouter
from pydantic import BaseModel

from app.models.domain import OptionSpread, SignalDirection
from app.agents.strategist.strategist_coordinator import options_strategist_agent

router = APIRouter(prefix="/api/strategist", tags=["Options Strategist"])


class StrategyBuildRequest(BaseModel):
    symbol: str
    direction: SignalDirection = SignalDirection.BULLISH


@router.post("/build-strategy", response_model=OptionSpread)
async def build_strategy_endpoint(req: StrategyBuildRequest):
    """Triggers Options Strategist agent pipeline to construct a vertical spread."""
    spread = await options_strategist_agent.construct_strategy(req.symbol, req.direction)
    return spread
