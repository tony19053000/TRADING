import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.agents.guardian.order_guardian import order_guardian
from app.agents.guardian.thesis_guardian import thesis_guardian
from app.agents.guardian.position_guardian import position_guardian
from app.agents.guardian.guardian_coordinator import guardian_agent
from app.models.agent_schemas import GuardianOutput
from app.models.domain import GuardianActionType

client = TestClient(app)


def test_order_guardian_reprice_and_cancel():
    # Test reprice suggestion when 15s elapsed
    res_reprice = order_guardian.inspect_unfilled_order("ORD-1", current_limit_price=2.50, max_acceptable_price=2.60, elapsed_seconds=15)
    assert res_reprice.action == GuardianActionType.REPRICE
    assert res_reprice.new_limit_price == 2.52

    # Test cancel suggestion when >60s elapsed
    res_cancel = order_guardian.inspect_unfilled_order("ORD-1", current_limit_price=2.50, max_acceptable_price=2.60, elapsed_seconds=75)
    assert res_cancel.action == GuardianActionType.CANCEL


def test_thesis_guardian():
    # Spot price $118 breached invalidation level $120 -> Cancel
    res_inval = thesis_guardian.audit_trade_thesis("NVDA", "BULLISH", current_price=118.0, invalidation_price=120.0)
    assert res_inval.action == GuardianActionType.CANCEL

    # Spot price $125 above invalidation level $120 -> Hold
    res_hold = thesis_guardian.audit_trade_thesis("NVDA", "BULLISH", current_price=125.0, invalidation_price=120.0)
    assert res_hold.action == GuardianActionType.HOLD


def test_position_guardian():
    # Profit target reached (+55%) -> Take Profit
    res_tp = position_guardian.monitor_filled_position("NVDA", unrealized_pl=110.0, cost_basis=200.0)
    assert res_tp.action == GuardianActionType.TAKE_PROFIT

    # Stop loss breached (-45%) -> Cut Loss
    res_sl = position_guardian.monitor_filled_position("NVDA", unrealized_pl=-90.0, cost_basis=200.0)
    assert res_sl.action == GuardianActionType.CUT_LOSS


@pytest.mark.asyncio
async def test_guardian_coordinator():
    res = await guardian_agent.run_guardian_check(
        order_id="ALP-TEST-123",
        symbol="NVDA",
        current_limit_price=2.50,
        max_acceptable_price=2.60,
        elapsed_seconds=12,
        spot_price=125.50
    )
    assert isinstance(res, GuardianOutput)
    assert res.action in [GuardianActionType.WAIT, GuardianActionType.REPRICE, GuardianActionType.CANCEL, GuardianActionType.HOLD]


def test_guardian_api_endpoint():
    payload = {
        "order_id": "ALP-TEST-456",
        "symbol": "AAPL",
        "current_limit_price": 2.50,
        "max_acceptable_price": 2.60,
        "elapsed_seconds": 15,
        "spot_price": 224.50,
        "invalidation_price": 215.00
    }
    response = client.post("/api/guardian/monitor", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "action" in data
    assert "reasoning" in data
