"""Regression tests for app/agents/guardian/guardian_coordinator.py.

Two fixes are covered:
  * `direction` is threaded through to thesis_guardian.audit_trade_thesis
    (it used to be hardcoded "BULLISH", so a bearish thesis could never invalidate).
  * `invalidation_price` is derived from the REAL spot when not supplied
    (bullish: spot * 0.96, bearish: spot * 1.04), and an explicitly supplied
    invalidation_price still wins.

Hermetic: order execution calls are mocked; no Alpaca, no Gemini.
"""
from unittest.mock import MagicMock, patch

import pytest

from app.agents.graph import workflow
from app.agents.guardian import guardian_coordinator as gc
from app.agents.guardian.guardian_coordinator import guardian_agent
from app.agents.guardian.thesis_guardian import thesis_guardian
from app.models.domain import GuardianActionType


@pytest.fixture(autouse=True)
def _reset_workflow():
    workflow.reset()
    yield
    workflow.reset()


@pytest.fixture
def thesis_spy():
    spy = MagicMock(wraps=thesis_guardian.audit_trade_thesis)
    with patch.object(gc.thesis_guardian, "audit_trade_thesis", spy):
        yield spy


@pytest.fixture
def no_broker_calls():
    """Guarantees no order-execution call ever leaves the process."""
    with patch.object(gc, "order_execution_service", MagicMock()) as svc:
        yield svc


@pytest.mark.asyncio
async def test_bullish_invalidation_derives_from_real_spot(thesis_spy, no_broker_calls):
    await guardian_agent.run_guardian_check(
        order_id=None, symbol="NVDA", spot_price=200.00, direction="BULLISH"
    )

    kwargs = thesis_spy.call_args.kwargs
    assert kwargs["initial_direction"] == "BULLISH"
    assert kwargs["current_price"] == 200.00
    assert kwargs["invalidation_price"] == pytest.approx(192.00)  # 200 * 0.96


@pytest.mark.asyncio
async def test_bearish_invalidation_derives_from_real_spot(thesis_spy, no_broker_calls):
    await guardian_agent.run_guardian_check(
        order_id=None, symbol="TSLA", spot_price=200.00, direction="BEARISH"
    )

    kwargs = thesis_spy.call_args.kwargs
    assert kwargs["initial_direction"] == "BEARISH", (
        "direction was not threaded through — thesis guardian saw "
        f"{kwargs['initial_direction']}"
    )
    assert kwargs["invalidation_price"] == pytest.approx(208.00)  # 200 * 1.04


@pytest.mark.asyncio
async def test_explicit_invalidation_price_overrides_the_derived_band(
    thesis_spy, no_broker_calls
):
    await guardian_agent.run_guardian_check(
        order_id=None,
        symbol="NVDA",
        spot_price=200.00,
        direction="BULLISH",
        invalidation_price=175.25,
    )

    kwargs = thesis_spy.call_args.kwargs
    assert kwargs["invalidation_price"] == 175.25
    assert kwargs["invalidation_price"] != pytest.approx(192.00)


@pytest.mark.asyncio
async def test_bearish_thesis_actually_invalidates_and_cancels(no_broker_calls):
    """Behavioural proof of the direction fix.

    Spot 200 above a bearish invalidation of 190 must CANCEL. With the old
    hardcoded "BULLISH" direction this branch could never fire.
    """
    out = await guardian_agent.run_guardian_check(
        order_id="ORD-BEAR-1",
        symbol="TSLA",
        spot_price=200.00,
        direction="BEARISH",
        invalidation_price=190.00,
    )

    assert out.action == GuardianActionType.CANCEL
    assert out.urgency_level == "IMMEDIATE"
    no_broker_calls.cancel_order.assert_called_once_with("ORD-BEAR-1")
    assert workflow.get_state()["status"] == "CANCELLED"


@pytest.mark.asyncio
async def test_bullish_thesis_invalidates_below_its_band(no_broker_calls):
    out = await guardian_agent.run_guardian_check(
        order_id="ORD-BULL-1",
        symbol="NVDA",
        spot_price=200.00,
        direction="BULLISH",
        invalidation_price=210.00,
    )

    assert out.action == GuardianActionType.CANCEL
    no_broker_calls.cancel_order.assert_called_once_with("ORD-BULL-1")


@pytest.mark.asyncio
async def test_intact_thesis_does_not_cancel(no_broker_calls):
    out = await guardian_agent.run_guardian_check(
        order_id=None, symbol="NVDA", spot_price=200.00, direction="BULLISH"
    )

    assert out.action == GuardianActionType.HOLD
    no_broker_calls.cancel_order.assert_not_called()
