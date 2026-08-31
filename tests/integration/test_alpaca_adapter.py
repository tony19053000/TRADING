from fastapi.testclient import TestClient
from app.main import app
from app.services.alpaca_adapter import alpaca_adapter

client = TestClient(app)


def test_alpaca_account_summary():
    acct = alpaca_adapter.get_account_summary()
    assert "buying_power" in acct
    assert acct["is_paper"] is True
    assert acct["buying_power"] > 0


def test_alpaca_latest_bars():
    bars = alpaca_adapter.get_latest_bars(["NVDA", "AAPL", "SPY"])
    assert "NVDA" in bars
    assert "AAPL" in bars
    assert "SPY" in bars
    assert bars["NVDA"]["close"] > 0
    assert bars["AAPL"]["volume"] > 0


def test_alpaca_option_chain():
    chain = alpaca_adapter.get_option_chain("NVDA")
    assert isinstance(chain, list)
    assert len(chain) > 0
    first_opt = chain[0]
    assert "strike_price" in first_opt
    assert "option_type" in first_opt
    assert "bid" in first_opt
    assert "ask" in first_opt
    assert first_opt["bid"] <= first_opt["ask"]


def test_alpaca_status_api():
    response = client.get("/api/system/alpaca-status")
    assert response.status_code == 200
    data = response.json()
    assert "is_configured" in data
    assert "account" in data
    assert data["account"]["is_paper"] is True


def test_watchlist_bars_api():
    response = client.get("/api/system/watchlist-bars")
    assert response.status_code == 200
    data = response.json()
    assert "SPY" in data
    assert "QQQ" in data
