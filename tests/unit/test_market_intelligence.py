import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.agents.market_intelligence.price_scout import price_action_scout
from app.agents.market_intelligence.news_scout import news_scout
from app.agents.market_intelligence.regime_scout import market_regime_scout
from app.agents.market_intelligence.scout_coordinator import market_intelligence_agent
from app.models.agent_schemas import PriceActionOutput, NewsScoutOutput, MarketRegimeOutput

client = TestClient(app)


def test_price_action_scout():
    prices = [100.0, 102.0, 104.0, 106.0, 108.0, 110.0]
    res = price_action_scout.analyze_symbol("NVDA", prices)
    assert isinstance(res, PriceActionOutput)
    assert res.ticker == "NVDA"
    assert res.direction.value in ["BULLISH", "BEARISH", "NEUTRAL"]


def test_news_scout():
    res = news_scout.analyze_news_context("AAPL")
    assert isinstance(res, NewsScoutOutput)
    assert res.ticker == "AAPL"
    assert res.sentiment in ["POSITIVE", "NEGATIVE", "NEUTRAL"]


def test_market_regime_scout():
    res = market_regime_scout.analyze_regime()
    assert isinstance(res, MarketRegimeOutput)
    assert len(res.regime_state) > 0


@pytest.mark.asyncio
async def test_market_intelligence_scan():
    candidates = await market_intelligence_agent.scan_watchlist(["NVDA", "AAPL"])
    assert isinstance(candidates, list)
    if candidates:
        first = candidates[0]
        assert first.ticker in ["NVDA", "AAPL"]
        assert first.confidence_score > 0.0


def test_scanner_api_endpoint():
    response = client.post("/api/scanner/scan", json={"symbols": ["NVDA", "SPY"]})
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
