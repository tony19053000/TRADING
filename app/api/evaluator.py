from typing import List, Dict, Any
from fastapi import APIRouter
from pydantic import BaseModel

from app.models.domain import OptionSpread, ExecutionProposal
from app.agents.evaluator.evaluator_coordinator import evaluator_agent
from app.agents.evaluator.memory_repo import memory_repo

router = APIRouter(prefix="/api/evaluator", tags=["Evaluator & Learning Memory"])


class PostMortemRequest(BaseModel):
    spread: OptionSpread
    execution_plan: ExecutionProposal
    actual_fill_price: float
    realized_pnl: float = 0.0
    regime: str = "TRENDING_UP"


@router.post("/post-mortem")
async def run_post_mortem_endpoint(req: PostMortemRequest):
    """Triggers Evaluator Agent post-trade analysis and stores lessons in SQLite memory."""
    res = await evaluator_agent.evaluate_trade_outcome(
        spread=req.spread,
        execution_plan=req.execution_plan,
        actual_fill_price=req.actual_fill_price,
        realized_pnl=req.realized_pnl,
        regime=req.regime
    )
    return res


@router.get("/history")
def get_learning_memory_history():
    """Retrieves all stored trade outcome post-mortems from SQLite database."""
    return memory_repo.get_all_records()
