import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.config import settings
from app.core.security import validate_paper_trading_safety, check_api_credentials_present

client = TestClient(app)


def test_paper_trading_security_check():
    """Ensure validate_paper_trading_safety succeeds on valid paper endpoint."""
    assert validate_paper_trading_safety() is True


def test_paper_trading_safety_rejection(monkeypatch):
    """Ensure system raises RuntimeError if URL is not paper trading."""
    monkeypatch.setattr(settings, "APCA_API_BASE_URL", "https://api.alpaca.markets")
    with pytest.raises(RuntimeError, match="CRITICAL SAFETY BLOCK"):
        validate_paper_trading_safety()


def test_root_endpoint():
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["app"] == "EdgeKeeper"
    assert data["mode"] == "PAPER_TRADING_ONLY"


def test_health_endpoint():
    response = client.get("/api/system/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["paper_trading_only"] is True


def test_config_endpoint():
    response = client.get("/api/system/config")
    assert response.status_code == 200
    data = response.json()
    assert "watchlist" in data
    assert "SPY" in data["watchlist"]
    assert data["primary_model"] == "gemini-3.6-flash"
    assert data["fallback_model"] == "gemini-3.5-flash-lite"


def test_credentials_check():
    creds = check_api_credentials_present()
    assert "paper_trading_only" in creds
    assert creds["paper_trading_only"] is True
