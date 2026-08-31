import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.agents.strategist.contract_scout import contract_scout
from app.agents.strategist.strategy_builder import strategy_builder
from app.agents.arena.adaptive_agent import adaptive_agent
from app.services.order_execution_service import order_execution_service
from app.models.domain import SignalDirection

client = TestClient(app)


def test_submit_paper_order_service():
    contracts = contract_scout.filter_usable_contracts("NVDA", "call")
    spread = strategy_builder.build_vertical_spread("NVDA", SignalDirection.BULLISH, contracts)
    plan = adaptive_agent.propose_plan(spread)

    res = order_execution_service.submit_paper_options_order(spread, plan, contracts_count=2)
    assert "order_id" in res
    assert res["is_paper"] is True
    assert res["contracts"] == 2
    assert res["status"] == "ACCEPTED"
    assert len(res["legs"]) == 2


def test_order_lifecycle_service():
    contracts = contract_scout.filter_usable_contracts("NVDA", "call")
    spread = strategy_builder.build_vertical_spread("NVDA", SignalDirection.BULLISH, contracts)
    plan = adaptive_agent.propose_plan(spread)

    order_info = order_execution_service.submit_paper_options_order(spread, plan)
    order_id = order_info["order_id"]

    status = order_execution_service.get_order_status(order_id)
    assert status["order_id"] == order_id

    reprice = order_execution_service.reprice_order(order_id, new_limit_price=2.55)
    assert reprice["new_limit_price"] == 2.55
    assert reprice["status"] == "REPLACED"

    cancel = order_execution_service.cancel_order(order_id)
    assert cancel["status"] == "CANCELLED"


def test_submit_order_api_endpoint():
    contracts = contract_scout.filter_usable_contracts("NVDA", "call")
    spread = strategy_builder.build_vertical_spread("NVDA", SignalDirection.BULLISH, contracts)
    plan = adaptive_agent.propose_plan(spread)

    payload = {
        "spread": spread.model_dump(),
        "execution_plan": plan.model_dump(),
        "contracts_count": 1
    }

    response = client.post("/api/orders/submit", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "order_id" in data
    assert data["is_paper"] is True
