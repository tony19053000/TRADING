import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.agents.portfolio.capital_allocator import capital_allocator
from app.agents.portfolio.exposure_agent import exposure_agent
from app.agents.portfolio.portfolio_coordinator import portfolio_risk_agent
from app.agents.strategist.contract_scout import contract_scout
from app.agents.strategist.strategy_builder import strategy_builder
from app.models.domain import SignalDirection, OptionSpread

client = TestClient(app)


def test_capital_allocator():
    # User risk = $500, max loss per contract = $200 -> 2 contracts
    res = capital_allocator.allocate_position(max_loss_per_contract=200.0, user_max_risk_dollars=500.0)
    assert res["recommended_contracts"] == 2
    assert res["total_max_loss"] == 400.0
    assert res["is_valid"] is True


def test_exposure_agent_checks():
    # Test valid single position
    res = exposure_agent.check_exposure_limits(
        ticker="NVDA",
        total_trade_max_loss=400.0,
        user_max_risk_dollars=500.0,
        active_positions=[]
    )
    assert res["is_approved"] is True
    assert res["duplicate_ticker"] is False

    # Test ticker duplication rejection
    res_dup = exposure_agent.check_exposure_limits(
        ticker="NVDA",
        total_trade_max_loss=400.0,
        user_max_risk_dollars=500.0,
        active_positions=[{"symbol": "NVDA260918C00125000"}]
    )
    assert res_dup["is_approved"] is False
    assert res_dup["duplicate_ticker"] is True


@pytest.mark.asyncio
async def test_portfolio_coordinator_audit():
    contracts = contract_scout.filter_usable_contracts("NVDA", "call")
    spread = strategy_builder.build_vertical_spread("NVDA", SignalDirection.BULLISH, contracts)
    audit = await portfolio_risk_agent.audit_trade_risk(spread, user_max_risk=500.0)
    assert "is_approved" in audit
    assert "contracts" in audit
    assert audit["total_max_loss"] <= 500.0


def test_portfolio_risk_api_endpoint():
    contracts = contract_scout.filter_usable_contracts("NVDA", "call")
    spread = strategy_builder.build_vertical_spread("NVDA", SignalDirection.BULLISH, contracts)
    payload = {
        "spread": spread.model_dump(),
        "user_max_risk": 500.0
    }
    response = client.post("/api/portfolio/audit-risk", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "is_approved" in data
    assert "contracts" in data
