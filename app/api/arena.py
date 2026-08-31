from typing import List
from fastapi import APIRouter
from pydantic import BaseModel

from app.models.domain import OptionSpread, ExecutionProposal
from app.agents.arena.aggressive_agent import aggressive_agent
from app.agents.arena.patient_agent import patient_agent
from app.agents.arena.adaptive_agent import adaptive_agent
from app.agents.arena.alternative_agent import alternative_agent

router = APIRouter(prefix="/api/arena", tags=["Execution Arena"])


class ProposalsRequest(BaseModel):
    spread: OptionSpread


@router.post("/proposals", response_model=List[ExecutionProposal])
def get_execution_proposals_endpoint(req: ProposalsRequest):
    """Generates 4 competing execution specialist proposals for a target OptionSpread."""
    return [
        aggressive_agent.propose_plan(req.spread),
        patient_agent.propose_plan(req.spread),
        adaptive_agent.propose_plan(req.spread),
        alternative_agent.propose_plan(req.spread)
    ]


class CompetitionRequest(BaseModel):
    spread: OptionSpread
    spot_price: float = 125.50
    regime: str = "TRENDING_UP"
    num_scenarios: int = 1000


@router.post("/run-competition")
async def run_competition_endpoint(req: CompetitionRequest):
    """Runs 4 specialist proposals across 1,000 futures scenarios and selects winner."""
    from app.agents.arena.arena_coordinator import execution_arena_agent
    result = await execution_arena_agent.run_execution_competition(
        spread=req.spread,
        spot_price=req.spot_price,
        regime=req.regime,
        num_scenarios=req.num_scenarios
    )
    return result

