import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services.audit_service import audit_service

client = TestClient(app)


def test_audit_service_record_and_retrieve():
    rec = audit_service.record_event(
        agent_name="Test Agent",
        event_type="TEST_EVENT",
        payload={"message": "Unit test event payload"}
    )
    assert rec.id is not None
    assert rec.agent_name == "Test Agent"

    timeline = audit_service.get_timeline_logs(limit=10)
    assert len(timeline) > 0
    assert any(log["agent_name"] == "Test Agent" for log in timeline)


def test_audit_timeline_api_endpoint():
    response = client.get("/api/audit/timeline?limit=10")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0
