import pytest
from datetime import datetime, timezone
from fastapi.testclient import TestClient

from app.main import app
from app.agents.council.bull_agent import bull_agent
from app.agents.council.critic_agent import critic_agent
from app.agents.council.judge_agent import opportunity_judge
from app.agents.council.council_coordinator import opportunity_council_agent
from app.models.agent_schemas import CouncilBullOutput, CouncilCriticOutput, CouncilJudgeOutput
from app.models.domain import OpportunityCandidate, SignalDirection, CouncilDecisionType

client = TestClient(app)


def test_bull_agent():
    res = bull_agent.build_bull_case("NVDA", "BULLISH", ["Breakout above $125"], ["Strong chip demand"])
    assert isinstance(res, CouncilBullOutput)
    assert res.confidence_rating > 0.0
    assert len(res.thesis) > 0


def test_critic_agent():
    res = critic_agent.build_critic_case("NVDA", "BULLISH", ["RSI 68"], "Strong momentum breakout")
    assert isinstance(res, CouncilCriticOutput)
    assert len(res.counter_arguments) > 0
    assert res.risk_severity in ["HIGH", "MEDIUM", "LOW"]


def test_opportunity_judge():
    bull_out = CouncilBullOutput(thesis="Bullish thesis", catalysts=["Vol breakout"], supporting_evidence=[], confidence_rating=0.85)
    critic_out = CouncilCriticOutput(counter_arguments=["Risk A"], identified_risks=["Overbought"], reasons_to_reject_or_wait=[], risk_severity="MEDIUM")
    res = opportunity_judge.evaluate_debate("NVDA", bull_out, critic_out, "TRENDING_UP")
    assert isinstance(res, CouncilJudgeOutput)
    assert res.decision in [CouncilDecisionType.APPROVE, CouncilDecisionType.WAIT, CouncilDecisionType.REJECT]


@pytest.mark.asyncio
async def test_council_coordinator_debate():
    cand = OpportunityCandidate(
        id="OPP-NVDA-123",
        ticker="NVDA",
        direction=SignalDirection.BULLISH,
        confidence_score=0.88,
        opportunity_strength="STRONG",
        market_regime="TRENDING_UP",
        price_evidence=["Moving average breakout"],
        news_evidence=["Positive quarterly outlook"],
        timestamp=datetime.now(timezone.utc).isoformat()
    )
    debate = await opportunity_council_agent.evaluate_candidate(cand)
    assert debate.opportunity_id == cand.id
    assert debate.judge_decision in [CouncilDecisionType.APPROVE, CouncilDecisionType.WAIT, CouncilDecisionType.REJECT]


def test_council_api_endpoint():
    cand_payload = {
        "id": "OPP-AAPL-456",
        "ticker": "AAPL",
        "direction": "BULLISH",
        "confidence_score": 0.82,
        "opportunity_strength": "STRONG",
        "market_regime": "TRENDING_UP",
        "price_evidence": ["20-day SMA support bounce"],
        "news_evidence": ["Services revenue expansion"],
        "timestamp": datetime.now(timezone.utc).isoformat()
    }
    response = client.post("/api/council/evaluate", json=cand_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["opportunity_id"] == "OPP-AAPL-456"
    assert data["judge_decision"] in ["APPROVE", "WAIT", "REJECT"]
