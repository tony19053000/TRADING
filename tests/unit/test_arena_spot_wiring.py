"""Regression tests for app/agents/arena/arena_coordinator.py spot/regime wiring.

The arena's `spot_price` / `regime` parameters default to 125.50 / TRENDING_UP.
These tests prove the caller-supplied values actually reach the Futures Engine
and the option repricer, rather than the defaults silently winning.

Hermetic: the Arena Judge's LLM call is mocked; no Gemini, no Alpaca.
"""
from unittest.mock import MagicMock, patch

import pytest

from app.agents.arena.arena_coordinator import execution_arena_agent
from app.agents.arena.arena_judge import arena_judge
from app.agents.graph import workflow
from app.models.agent_schemas import ArenaDecisionOutput
from app.models.domain import (
    ExecutionSpecialistType,
    OptionContract,
    OptionSpread,
    StrategyType,
)

REAL_SPOT = 987.65
REAL_REGIME = "HIGH_VOLATILITY"


@pytest.fixture(autouse=True)
def _reset_workflow():
    workflow.reset()
    yield
    workflow.reset()


def _contract(symbol: str, strike: float, opt_type: str = "call") -> OptionContract:
    return OptionContract(
        symbol=symbol,
        underlying_symbol="NVDA",
        expiration_date="2026-09-18",
        strike_price=strike,
        option_type=opt_type,
        bid=2.40,
        ask=2.60,
        mid=2.50,
        volume=500,
        open_interest=1000,
        delta=0.55,
        gamma=0.04,
    )


def _spread() -> OptionSpread:
    return OptionSpread(
        strategy_type=StrategyType.BULL_CALL_SPREAD,
        underlying_symbol="NVDA",
        expiration_date="2026-09-18",
        long_contract=_contract("NVDA260918C00120000", 120.0),
        short_contract=_contract("NVDA260918C00130000", 130.0),
        spread_width=10.0,
        net_debit=2.50,
        max_loss_per_contract=250.0,
        max_profit_per_contract=750.0,
        break_even=122.50,
        reward_to_risk_ratio=3.0,
    )


def _judge_output() -> ArenaDecisionOutput:
    return ArenaDecisionOutput(
        winning_specialist=ExecutionSpecialistType.ADAPTIVE,
        decision_reasoning="mocked arena judge",
        scenario_evidence_summary="mocked",
        key_advantages=["mocked"],
    )


@pytest.mark.asyncio
async def test_real_spot_and_regime_reach_the_futures_engine():
    import app.agents.arena.arena_coordinator as arena_mod

    real_generate = arena_mod.generate_market_futures
    real_reprice = arena_mod.reprice_spread_along_paths

    gen_spy = MagicMock(wraps=real_generate)
    reprice_spy = MagicMock(wraps=real_reprice)

    with patch.object(arena_mod, "generate_market_futures", gen_spy), \
         patch.object(arena_mod, "reprice_spread_along_paths", reprice_spy), \
         patch.object(arena_judge, "judge_competition", return_value=_judge_output()):
        result = await execution_arena_agent.run_execution_competition(
            _spread(),
            spot_price=REAL_SPOT,
            regime=REAL_REGIME,
            num_scenarios=50,
        )

    gen_kwargs = gen_spy.call_args.kwargs
    assert gen_kwargs["spot"] == REAL_SPOT, (
        f"futures engine got spot {gen_kwargs['spot']}, expected {REAL_SPOT}"
    )
    assert gen_kwargs["regime"] == REAL_REGIME
    assert gen_kwargs["spot"] != 125.50
    assert gen_kwargs["regime"] != "TRENDING_UP"

    # Every specialist's repricing must be anchored to the same real spot.
    assert reprice_spy.call_count == 4
    for call in reprice_spy.call_args_list:
        assert call.kwargs["initial_spot"] == REAL_SPOT

    assert result["num_scenarios_simulated"] == 50
    assert result["winning_proposal"]["specialist_type"] == ExecutionSpecialistType.ADAPTIVE.value


@pytest.mark.asyncio
async def test_arena_defaults_remain_available_when_caller_omits_spot():
    """Defaults still apply if no spot is threaded in (the documented fallback)."""
    import app.agents.arena.arena_coordinator as arena_mod

    gen_spy = MagicMock(wraps=arena_mod.generate_market_futures)

    with patch.object(arena_mod, "generate_market_futures", gen_spy), \
         patch.object(arena_judge, "judge_competition", return_value=_judge_output()):
        await execution_arena_agent.run_execution_competition(_spread(), num_scenarios=25)

    assert gen_spy.call_args.kwargs["spot"] == 125.50
    assert gen_spy.call_args.kwargs["regime"] == "TRENDING_UP"


@pytest.mark.asyncio
async def test_arena_publishes_selected_plan_into_workflow_state():
    with patch.object(arena_judge, "judge_competition", return_value=_judge_output()):
        await execution_arena_agent.run_execution_competition(
            _spread(), spot_price=REAL_SPOT, regime=REAL_REGIME, num_scenarios=25
        )

    state = workflow.get_state()
    assert state["status"] == "EXECUTING"
    assert state["selected_execution_plan"] is not None
    assert len(state["execution_proposals"]) == 4
    assert len(state["simulation_results"]) == 4
