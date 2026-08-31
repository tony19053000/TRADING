import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.agents.strategist.contract_scout import contract_scout
from app.agents.strategist.strategy_builder import strategy_builder
from app.agents.arena.aggressive_agent import aggressive_agent
from app.agents.arena.patient_agent import patient_agent
from app.agents.arena.adaptive_agent import adaptive_agent
from app.agents.arena.alternative_agent import alternative_agent
from app.models.domain import SignalDirection, ExecutionProposal, ExecutionSpecialistType

client = TestClient(app)


def test_execution_specialists_distinct_proposals():
    contracts = contract_scout.filter_usable_contracts("NVDA", "call")
    spread = strategy_builder.build_vertical_spread("NVDA", SignalDirection.BULLISH, contracts)

    p_agg = aggressive_agent.propose_plan(spread)
    p_pat = patient_agent.propose_plan(spread)
    p_ada = adaptive_agent.propose_plan(spread)
    p_alt = alternative_agent.propose_plan(spread)

    assert p_agg.specialist_type == ExecutionSpecialistType.AGGRESSIVE
    assert p_pat.specialist_type == ExecutionSpecialistType.PATIENT
    assert p_ada.specialist_type == ExecutionSpecialistType.ADAPTIVE
    assert p_alt.specialist_type == ExecutionSpecialistType.ALTERNATIVE_CONTRACT

    # Verify specialists produce materially different limit pricing
    assert p_pat.initial_limit_price < p_ada.initial_limit_price < p_agg.initial_limit_price
    assert p_agg.expected_fill_probability > p_pat.expected_fill_probability


def test_arena_proposals_api_endpoint():
    contracts = contract_scout.filter_usable_contracts("NVDA", "call")
    spread = strategy_builder.build_vertical_spread("NVDA", SignalDirection.BULLISH, contracts)

    response = client.post("/api/arena/proposals", json={"spread": spread.model_dump()})
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 4
    types = [p["specialist_type"] for p in data]
    assert "AGGRESSIVE" in types
    assert "PATIENT" in types
    assert "ADAPTIVE" in types
    assert "ALTERNATIVE_CONTRACT" in types
