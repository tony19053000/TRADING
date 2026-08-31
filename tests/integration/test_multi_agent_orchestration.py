import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.agents.orchestrator import orchestrator_agent

client = TestClient(app)


@pytest.mark.asyncio
async def test_full_multi_agent_autonomous_cycle():
    state = await orchestrator_agent.start_autopilot(watchlist=["NVDA"], max_risk=500.0)
    assert state["status"] in ["COMPLETED", "REJECTED", "IDLE"]
    assert "workflow_id" in state
    assert len(state["logs"]) > 0


def test_workflow_start_api_endpoint():
    payload = {
        "watchlist": ["NVDA", "AAPL"],
        "max_risk": 500.0
    }
    response = client.post("/api/workflow/start", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "workflow_id" in data["state"]
    assert data["state"]["status"] in ["COMPLETED", "REJECTED", "IDLE", "SCANNING"]

