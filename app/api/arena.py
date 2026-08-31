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
