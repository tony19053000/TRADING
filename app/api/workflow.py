import asyncio
from typing import List, Optional
from fastapi import APIRouter
from pydantic import BaseModel

from app.agents.orchestrator import orchestrator_agent
from app.agents.graph import workflow

router = APIRouter(prefix="/api/workflow", tags=["Autopilot Workflow"])


class StartWorkflowRequest(BaseModel):
    max_risk: float = 500.00
    watchlist: Optional[List[str]] = None


@router.post("/start")
async def start_workflow(req: StartWorkflowRequest):
    """Starts the autonomous EdgeKeeper trading autopilot graph in the background."""
    asyncio.create_task(orchestrator_agent.start_autopilot(watchlist=req.watchlist, max_risk=req.max_risk))
    return {"status": "ok", "state": workflow.get_state(), "message": "Workflow started"}


@router.post("/stop")
async def stop_workflow():
    """Stops/pauses the active EdgeKeeper trading autopilot graph."""
    res = await orchestrator_agent.stop_autopilot()
    return {"status": "ok", "state": res}


@router.get("/status")
async def get_workflow_status():
    """Returns current active workflow state and history logs."""
    return workflow.get_state()
