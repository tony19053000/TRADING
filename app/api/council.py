from fastapi import APIRouter
from app.agents.council.council_coordinator import opportunity_council_agent
from app.models.domain import OpportunityCandidate, OpportunityDebate

router = APIRouter(prefix="/api/council", tags=["Opportunity Council"])


@router.post("/evaluate", response_model=OpportunityDebate)
async def evaluate_candidate_endpoint(candidate: OpportunityCandidate):
    """Triggers Opportunity Council debate across Bull, Critic, and Judge sub-agents."""
    debate = await opportunity_council_agent.evaluate_candidate(candidate)
    return debate
