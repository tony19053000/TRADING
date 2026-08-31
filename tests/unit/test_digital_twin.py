import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.agents.strategist.contract_scout import contract_scout
from app.agents.strategist.strategy_builder import strategy_builder
from app.agents.arena.adaptive_agent import adaptive_agent
from app.twin.counterfactual_engine import run_counterfactual_benchmark
from app.models.domain import SignalDirection, DigitalTwinComparison

client = TestClient(app)


def test_digital_twin_counterfactual_engine():
    contracts = contract_scout.filter_usable_contracts("NVDA", "call")
    spread = strategy_builder.build_vertical_spread("NVDA", SignalDirection.BULLISH, contracts)
    plan = adaptive_agent.propose_plan(spread)

    cmp = run_counterfactual_benchmark(spread, plan)
    assert isinstance(cmp, DigitalTwinComparison)
    assert cmp.edgekeeper_fill_price <= cmp.naive_baseline_fill_price
    assert cmp.edge_preserved_dollars >= 0.0
    assert cmp.execution_alpha_bps >= 0.0
    assert 0.0 <= cmp.slippage_reduction_percent <= 100.0


def test_digital_twin_api_endpoint():
    contracts = contract_scout.filter_usable_contracts("NVDA", "call")
    spread = strategy_builder.build_vertical_spread("NVDA", SignalDirection.BULLISH, contracts)
    plan = adaptive_agent.propose_plan(spread)

    payload = {
        "spread": spread.model_dump(),
        "execution_plan": plan.model_dump()
    }
    response = client.post("/api/twin/benchmark", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "edgekeeper_fill_price" in data
    assert "naive_baseline_fill_price" in data
    assert "edge_preserved_dollars" in data
    assert "execution_alpha_bps" in data
