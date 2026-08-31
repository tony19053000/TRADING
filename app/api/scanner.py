from typing import List, Optional
from fastapi import APIRouter
from pydantic import BaseModel

from app.config import settings
from app.agents.market_intelligence.scout_coordinator import market_intelligence_agent
from app.models.domain import OpportunityCandidate

router = APIRouter(prefix="/api/scanner", tags=["Market Scanner"])


class ScanRequest(BaseModel):
    symbols: Optional[List[str]] = None


@router.post("/scan", response_model=List[OpportunityCandidate])
async def trigger_market_scan(req: ScanRequest):
    """Triggers Market Intelligence Agent scan across watchlist symbols."""
    target_symbols = req.symbols or settings.watchlist_symbols
    candidates = await market_intelligence_agent.scan_watchlist(target_symbols)
    return candidates
