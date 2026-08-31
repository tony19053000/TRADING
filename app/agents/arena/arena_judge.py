import logging
from typing import Dict, Any, List

from app.models.domain import OptionSpread, ExecutionProposal, SimulationSummary
from app.models.agent_schemas import ArenaDecisionOutput
from app.services.gemini_client import gemini_client

logger = logging.getLogger(__name__)


class ArenaJudge:
    """
    Execution Arena Judge (part of Primary Agent 6).
    Evaluates scenario simulation outcomes across all 4 competing execution proposals and selects the most robust plan.
    """

    def judge_competition(
        self,
        spread: OptionSpread,
        proposals: List[ExecutionProposal],
        sim_summaries: Dict[str, SimulationSummary]
    ) -> ArenaDecisionOutput:
        summary_text = "\n".join([
            f"- {spec_name}: Fill Rate {summary.fill_rate_percent}%, Avg Friction ${summary.avg_execution_friction:.2f}, Robustness Score {summary.robustness_score}"
            for spec_name, summary in sim_summaries.items()
        ])

        prompt = f"""
        You are the Execution Arena Judge evaluating 4 execution strategies for {spread.strategy_type.value} on {spread.underlying_symbol}:
        Simulation Results across 1,000 Market Futures:
        {summary_text}

        Select the winning specialist based strictly on scenario evidence (highest robustness, low friction, reliable fill rate).
        """

        try:
            return gemini_client.generate_structured(
                prompt=prompt,
                response_schema=ArenaDecisionOutput,
                system_instruction="You are the Execution Arena Judge. Select the winning strategy based on quantitative scenario evidence strictly formatted in valid JSON matching the schema."
            )
        except Exception as e:
            logger.warning("ArenaJudge LLM call failed for %s: %s. Using deterministic quantitative score selection.", spread.underlying_symbol, e)
            # Deterministic quantitative fallback: highest robustness_score wins
            best_spec = max(sim_summaries.items(), key=lambda item: item[1].robustness_score)[0]
            from app.models.domain import ExecutionSpecialistType
            winner_enum = ExecutionSpecialistType(best_spec)

            return ArenaDecisionOutput(
                winning_specialist=winner_enum,
                decision_reasoning=f"Selected {best_spec} based on highest quantitative scenario robustness score.",
                scenario_evidence_summary=summary_text,
                key_advantages=["Highest simulation fill rate with controlled execution friction"]
            )


arena_judge = ArenaJudge()
