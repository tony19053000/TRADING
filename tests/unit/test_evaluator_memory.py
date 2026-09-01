import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.agents.strategist.contract_scout import contract_scout
from app.agents.strategist.strategy_builder import strategy_builder
from app.agents.arena.adaptive_agent import adaptive_agent
from app.agents.evaluator.evaluator_coordinator import evaluator_agent
from app.agents.evaluator.memory_repo import memory_repo
from app.models.domain import SignalDirection

client = TestClient(app)


@pytest.mark.asyncio
async def test_evaluator_agent_post_mortem():
    contracts = contract_scout.filter_usable_contracts("NVDA", "call")
    spread = strategy_builder.build_vertical_spread("NVDA", SignalDirection.BULLISH, contracts)
    plan = adaptive_agent.propose_plan(spread)

    res = await evaluator_agent.evaluate_trade_outcome(
        spread=spread,
        execution_plan=plan,
        actual_fill_price=2.52,
        realized_pnl=120.0,
        regime="TRENDING_UP"
    )

    assert "post_mortem" in res
    assert "record_id" in res
    assert isinstance(res["post_mortem"]["execution_quality_grade"], str)
    assert len(res["post_mortem"]["execution_quality_grade"]) > 0

    # Verify stored in SQLite memory repository
    lessons = memory_repo.get_lessons_by_symbol("NVDA")
    assert len(lessons) > 0


def test_evaluator_api_endpoints():
    contracts = contract_scout.filter_usable_contracts("NVDA", "call")
    spread = strategy_builder.build_vertical_spread("NVDA", SignalDirection.BULLISH, contracts)
    plan = adaptive_agent.propose_plan(spread)

    payload = {
        "spread": spread.model_dump(),
        "execution_plan": plan.model_dump(),
        "actual_fill_price": 2.52,
        "realized_pnl": 120.0,
        "regime": "TRENDING_UP"
    }

    response = client.post("/api/evaluator/post-mortem", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "post_mortem" in data

    hist_resp = client.get("/api/evaluator/history")
    assert hist_resp.status_code == 200
    hist_data = hist_resp.json()
    assert isinstance(hist_data, list)
    assert len(hist_data) > 0
