import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.agents.strategist.contract_scout import contract_scout
from app.agents.strategist.strategy_builder import strategy_builder
from app.agents.arena.arena_judge import arena_judge
from app.agents.arena.arena_coordinator import execution_arena_agent
from app.models.domain import SignalDirection, ExecutionSpecialistType
from app.models.agent_schemas import ArenaDecisionOutput

client = TestClient(app)


@pytest.mark.asyncio
async def test_execution_arena_competition():
    contracts = contract_scout.filter_usable_contracts("NVDA", "call")
    spread = strategy_builder.build_vertical_spread("NVDA", SignalDirection.BULLISH, contracts)

    res = await execution_arena_agent.run_execution_competition(spread, spot_price=125.50, num_scenarios=100)
    assert "winning_proposal" in res
    assert "judge_decision" in res
    assert "simulation_summaries" in res
    assert res["winning_proposal"]["specialist_type"] in ["AGGRESSIVE", "PATIENT", "ADAPTIVE", "ALTERNATIVE_CONTRACT"]


def test_arena_competition_api_endpoint():
    contracts = contract_scout.filter_usable_contracts("NVDA", "call")
    spread = strategy_builder.build_vertical_spread("NVDA", SignalDirection.BULLISH, contracts)

    payload = {
        "spread": spread.model_dump(),
        "spot_price": 125.50,
        "regime": "TRENDING_UP",
        "num_scenarios": 100
    }
    response = client.post("/api/arena/run-competition", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "winning_proposal" in data
    assert "judge_decision" in data
