import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.services.gemini_client import gemini_client
from app.models.agent_schemas import CouncilJudgeOutput
from app.models.domain import CouncilDecisionType

client = TestClient(app)


def test_gemini_client_fallback():
    judge_out = gemini_client.generate_structured(
        prompt="Synthesize council debate for NVDA trade",
        response_schema=CouncilJudgeOutput
    )
    assert isinstance(judge_out, CouncilJudgeOutput)
    assert judge_out.decision in [CouncilDecisionType.APPROVE, CouncilDecisionType.WAIT, CouncilDecisionType.REJECT]


def test_workflow_start_api():
    response = client.post("/api/workflow/start", json={"max_risk": 500.0, "watchlist": ["NVDA", "AAPL"]})
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["state"]["status"] in ["COMPLETED", "REJECTED", "IDLE", "SCANNING"]



def test_workflow_status_api():
    response = client.get("/api/workflow/status")
    assert response.status_code == 200
    data = response.json()
    assert "workflow_id" in data
    assert "status" in data


def test_workflow_stop_api():
    response = client.post("/api/workflow/stop")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["state"]["status"] == "IDLE"
