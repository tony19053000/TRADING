import asyncio
import logging
from typing import Dict, Any, List

from app.models.domain import OptionSpread, ExecutionProposal, SimulationSummary
from app.agents.arena.aggressive_agent import aggressive_agent
from app.agents.arena.patient_agent import patient_agent
from app.agents.arena.adaptive_agent import adaptive_agent
from app.agents.arena.alternative_agent import alternative_agent
from app.agents.arena.arena_judge import arena_judge
from app.futures.scenario_generator import generate_market_futures
from app.futures.option_repricer import reprice_spread_along_paths
from app.futures.evaluator import evaluate_simulation_results
from app.agents.graph import workflow

logger = logging.getLogger(__name__)


class ExecutionArenaAgent:
    """
    Primary Agent 6: Execution Arena Agent.
    Runs 4 specialized execution proposals across 1,000 futures scenario paths,
    passes quantitative evidence to the Arena Judge, and selects the winning plan.
    """

    def __init__(self):
        self.name = "Execution Arena Agent"

    async def run_execution_competition(
        self,
        spread: OptionSpread,
        spot_price: float = 125.50,
        regime: str = "TRENDING_UP",
        num_scenarios: int = 1000
    ) -> Dict[str, Any]:
        logger.info("Execution Arena running competition across %d futures for %s", num_scenarios, spread.underlying_symbol)

        # 1. Collect proposals from all 4 specialists
        proposals = [
            aggressive_agent.propose_plan(spread),
            patient_agent.propose_plan(spread),
            adaptive_agent.propose_plan(spread),
            alternative_agent.propose_plan(spread)
        ]

        # 2. Generate 1,000 scenario futures via Futures Engine
        futures = generate_market_futures(
            spot=spot_price,
            regime=regime,
            num_scenarios=num_scenarios
        )

        # 3. Simulate and evaluate each proposal
        sim_summaries: Dict[str, SimulationSummary] = {}
        for prop in proposals:
            repriced = reprice_spread_along_paths(
                initial_spot=spot_price,
                initial_spread_value=prop.initial_limit_price,
                delta=spread.long_contract.delta or 0.50,
                gamma=spread.long_contract.gamma or 0.03,
                terminal_prices=futures["terminal_prices"],
                spread_multipliers=futures["spread_multipliers"]
            )
            summary = evaluate_simulation_results(repriced, prop.initial_limit_price)
            sim_summaries[prop.specialist_type.value] = summary

        # 4. Arena Judge selects winner
        judge_decision = await asyncio.to_thread(arena_judge.judge_competition, spread, proposals, sim_summaries)

        # Find winning proposal object
        winning_proposal = next(
            p for p in proposals if p.specialist_type == judge_decision.winning_specialist
        )

        result = {
            "winning_proposal": winning_proposal.model_dump(),
            "judge_decision": judge_decision.model_dump(),
            "simulation_summaries": {k: v.model_dump() for k, v in sim_summaries.items()},
            "num_scenarios_simulated": num_scenarios
        }

        # Update LangGraph workflow state
        await workflow.update_state({
            "status": "EXECUTING",
            "execution_proposals": [p.model_dump() for p in proposals],
            "simulation_results": result["simulation_summaries"],
            "selected_execution_plan": winning_proposal.model_dump(),
            "log_message": (
                f"Execution Arena selected {winning_proposal.specialist_type.value} specialist "
                f"after simulating {num_scenarios} futures: {judge_decision.decision_reasoning}"
            )
        }, agent_name=self.name)

        return result


execution_arena_agent = ExecutionArenaAgent()
