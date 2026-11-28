"""Regression tests for the Opportunity Council REJECT / WAIT branches of
app/agents/orchestrator.py.

Two fixes are covered:
  * the REJECT branch read `debate_res.judge_rationale`, an attribute that does
    not exist on OpportunityDebate, so any REJECT verdict crashed the cycle with
    AttributeError. It must now log and advance to the next ticker.
  * a WAIT verdict must never reach order submission.

Hermetic: every agent boundary is mocked. No Gemini, no Alpaca, no order ever
leaves the process. The cycle coroutine is awaited directly rather than through
/api/workflow/start, whose asyncio.create_task would swallow exceptions.
"""
import contextlib
from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

import app.agents.orchestrator as orch_mod
from app.agents.graph import workflow
from app.agents.orchestrator import orchestrator_agent
from app.models.domain import (
    CouncilDecisionType,
    ExecutionProposal,
    ExecutionSpecialistType,
    OpportunityCandidate,
    OpportunityDebate,
    OptionContract,
    OptionSpread,
    SignalDirection,
    StrategyType,
)
from tests.integration.conftest import _no_sleep, new_logs as _new_logs


def _candidate(ticker: str, direction=SignalDirection.BULLISH,
               regime="TRENDING_UP") -> OpportunityCandidate:
    return OpportunityCandidate(
        id=f"OPP-{ticker}-1",
        ticker=ticker,
        direction=direction,
        confidence_score=0.82,
        opportunity_strength="STRONG",
        market_regime=regime,
        price_evidence=["mocked price evidence"],
        news_evidence=["mocked news evidence"],
        timestamp=datetime.now(timezone.utc).isoformat(),
    )


def _debate(candidate: OpportunityCandidate,
            decision: CouncilDecisionType) -> OpportunityDebate:
    return OpportunityDebate(
        opportunity_id=candidate.id,
        bull_case="mocked bull case",
        bull_confidence=0.8,
        critic_case="mocked critic case",
        critic_risk_level="MEDIUM",
        judge_decision=decision,
        judge_reasoning=f"mocked {decision.value} reasoning for {candidate.ticker}",
        invalidation_conditions=["close below 20d SMA"],
    )


def _contract(symbol: str, strike: float) -> OptionContract:
    return OptionContract(
        symbol=symbol, underlying_symbol="NVDA", expiration_date="2026-09-18",
        strike_price=strike, option_type="call", bid=2.40, ask=2.60, mid=2.50,
        volume=500, open_interest=1000, delta=0.55, gamma=0.04,
    )


def _spread(underlying="NVDA") -> OptionSpread:
    return OptionSpread(
        strategy_type=StrategyType.BULL_CALL_SPREAD,
        underlying_symbol=underlying,
        expiration_date="2026-09-18",
        long_contract=_contract(f"{underlying}260918C00120000", 120.0),
        short_contract=_contract(f"{underlying}260918C00130000", 130.0),
        spread_width=10.0, net_debit=2.50, max_loss_per_contract=250.0,
        max_profit_per_contract=750.0, break_even=122.50, reward_to_risk_ratio=3.0,
    )


def _plan() -> ExecutionProposal:
    return ExecutionProposal(
        specialist_type=ExecutionSpecialistType.ADAPTIVE,
        strategy_name="Adaptive Ladder",
        initial_limit_price=2.47,
        max_acceptable_price=2.60,
        repricing_logic="step 0.02 every 10s",
        waiting_interval_sec=10,
        cancellation_condition="cancel after 60s",
        expected_fill_probability=0.92,
        expected_execution_friction=12.0,
        rationale="mocked plan",
    )


@contextlib.contextmanager
def orchestrator_harness(candidates, debates, spot=125.50, risk_approved=True):
    """Patches every external/agent boundary the orchestrator touches."""
    order_service = MagicMock()
    order_service.submit_paper_options_order.return_value = {
        "order_id": "MOCK-ORDER-1",
        "underlying_symbol": "NVDA",
        "status": "ACCEPTED",
        "is_simulated": True,
        "is_paper": True,
    }
    arena_mock = AsyncMock(return_value={"winning_proposal": _plan().model_dump()})
    bars_mock = MagicMock(return_value={
        c.ticker: {"symbol": c.ticker, "close": spot} for c in candidates
    })
    risk_mock = AsyncMock(return_value={
        "is_approved": risk_approved,
        "contracts": 2,
        "rejection_reasons": [] if risk_approved else ["max risk exceeded"],
    })

    with contextlib.ExitStack() as stack:
        p = stack.enter_context
        p(patch("asyncio.sleep", new=_no_sleep))
        p(patch.object(orch_mod.market_intelligence_agent, "scan_watchlist",
                       AsyncMock(return_value=candidates)))
        council = p(patch.object(orch_mod.opportunity_council_agent, "evaluate_candidate",
                                 AsyncMock(side_effect=debates)))
        strategist = p(patch.object(orch_mod.options_strategist_agent, "construct_strategy",
                                    AsyncMock(side_effect=lambda t, d: _spread(t))))
        p(patch.object(orch_mod.portfolio_risk_agent, "audit_trade_risk", risk_mock))
        p(patch.object(orch_mod.execution_arena_agent, "run_execution_competition",
                       arena_mock))
        p(patch.object(orch_mod, "order_execution_service", order_service))
        guardian = p(patch.object(orch_mod.guardian_agent, "run_guardian_check",
                                  AsyncMock()))
        p(patch.object(orch_mod.evaluator_agent, "evaluate_trade_outcome", AsyncMock()))
        p(patch.object(orch_mod.alpaca_adapter, "get_latest_bars", bars_mock))

        yield {
            "order_service": order_service,
            "arena": arena_mock,
            "council": council,
            "strategist": strategist,
            "guardian": guardian,
        }


# --------------------------------------------------------------------------
# Schema shape (the attribute the REJECT branch used to read)
# --------------------------------------------------------------------------

def test_opportunity_debate_exposes_judge_reasoning_not_judge_rationale():
    fields = OpportunityDebate.model_fields
    assert "judge_reasoning" in fields
    assert "judge_rationale" not in fields

    debate = _debate(_candidate("NVDA"), CouncilDecisionType.REJECT)
    assert isinstance(debate.judge_reasoning, str)
    assert not hasattr(debate, "judge_rationale")


# --------------------------------------------------------------------------
# REJECT path
# --------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_reject_verdict_advances_to_next_ticker_and_completes():
    rejected = _candidate("NVDA")
    approved = _candidate("AAPL")
    debates = [
        _debate(rejected, CouncilDecisionType.REJECT),
        _debate(approved, CouncilDecisionType.APPROVE),
    ]

    pre_len = len(workflow._current_state["logs"])
    with orchestrator_harness([rejected, approved], debates) as mocks:
        state = await orchestrator_agent.execute_full_autonomous_cycle(
            watchlist_symbols=["NVDA", "AAPL"], max_risk=500.0
        )

    assert state["status"] == "COMPLETED"
    assert mocks["council"].await_count == 2, "cycle did not advance past the REJECT"
    mocks["strategist"].assert_awaited_once()
    assert mocks["strategist"].await_args.args[0] == "AAPL"
    mocks["order_service"].submit_paper_options_order.assert_called_once()

    messages = " | ".join(log["message"] for log in _new_logs(pre_len, state))
    assert "rejected NVDA" in messages
    assert "REJECT" in messages


@pytest.mark.asyncio
async def test_all_reject_finishes_idle_without_ordering():
    cands = [_candidate("NVDA"), _candidate("AAPL")]
    debates = [_debate(c, CouncilDecisionType.REJECT) for c in cands]

    with orchestrator_harness(cands, debates) as mocks:
        state = await orchestrator_agent.execute_full_autonomous_cycle(
            watchlist_symbols=["NVDA", "AAPL"], max_risk=500.0
        )

    assert state["status"] == "IDLE"
    mocks["order_service"].submit_paper_options_order.assert_not_called()
    assert "None passed Opportunity Council" in state["logs"][-1]["message"]


@pytest.mark.asyncio
async def test_reject_branch_publishes_rejected_status():
    cands = [_candidate("NVDA")]
    pre_len = len(workflow._current_state["logs"])
    with orchestrator_harness(cands, [_debate(cands[0], CouncilDecisionType.REJECT)]):
        state = await orchestrator_agent.execute_full_autonomous_cycle(
            watchlist_symbols=["NVDA"], max_risk=500.0
        )

    statuses = [log["status"] for log in _new_logs(pre_len, state)]
    assert "REJECTED" in statuses


# --------------------------------------------------------------------------
# WAIT path
# --------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_wait_verdict_never_places_an_order():
    cands = [_candidate("NVDA"), _candidate("AAPL"), _candidate("MSFT")]
    debates = [_debate(c, CouncilDecisionType.WAIT) for c in cands]

    with orchestrator_harness(cands, debates) as mocks:
        state = await orchestrator_agent.execute_full_autonomous_cycle(
            watchlist_symbols=["NVDA", "AAPL", "MSFT"], max_risk=500.0
        )

    mocks["order_service"].submit_paper_options_order.assert_not_called()
    mocks["arena"].assert_not_awaited()
    mocks["strategist"].assert_not_awaited()
    mocks["guardian"].assert_not_awaited()
    assert state["alpaca_order"] is None
    assert state["status"] == "IDLE"
    assert mocks["council"].await_count == 3


@pytest.mark.asyncio
async def test_wait_branch_uses_waiting_status_and_reasoning():
    cands = [_candidate("NVDA")]
    pre_len = len(workflow._current_state["logs"])
    with orchestrator_harness(cands, [_debate(cands[0], CouncilDecisionType.WAIT)]):
        state = await orchestrator_agent.execute_full_autonomous_cycle(
            watchlist_symbols=["NVDA"], max_risk=500.0
        )

    cycle_logs = _new_logs(pre_len, state)
    statuses = [log["status"] for log in cycle_logs]
    assert "WAITING" in statuses
    assert "REJECTED" not in statuses

    messages = " | ".join(log["message"] for log in cycle_logs)
    assert "deferred (WAIT on) NVDA" in messages
    assert "mocked WAIT reasoning for NVDA" in messages


@pytest.mark.asyncio
async def test_wait_then_approve_still_reaches_execution():
    waited = _candidate("NVDA")
    approved = _candidate("MSFT")
    debates = [
        _debate(waited, CouncilDecisionType.WAIT),
        _debate(approved, CouncilDecisionType.APPROVE),
    ]

    with orchestrator_harness([waited, approved], debates) as mocks:
        state = await orchestrator_agent.execute_full_autonomous_cycle(
            watchlist_symbols=["NVDA", "MSFT"], max_risk=500.0
        )

    assert state["status"] == "COMPLETED"
    mocks["order_service"].submit_paper_options_order.assert_called_once()
    assert mocks["strategist"].await_args.args[0] == "MSFT"


# --------------------------------------------------------------------------
# Portfolio risk rejection
# --------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_risk_rejection_blocks_order_submission():
    cands = [_candidate("NVDA")]
    debates = [_debate(cands[0], CouncilDecisionType.APPROVE)]

    with orchestrator_harness(cands, debates, risk_approved=False) as mocks:
        state = await orchestrator_agent.execute_full_autonomous_cycle(
            watchlist_symbols=["NVDA"], max_risk=500.0
        )

    mocks["order_service"].submit_paper_options_order.assert_not_called()
    assert state["status"] == "IDLE"
    messages = " | ".join(log["message"] for log in state["logs"])
    assert "Portfolio Risk Agent rejected NVDA" in messages
