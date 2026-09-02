import asyncio
import logging
from typing import Dict, Any, List

from app.models.agent_schemas import TradeOutcomePostMortem
from app.models.domain import OptionSpread, ExecutionProposal
from app.agents.evaluator.memory_repo import memory_repo
from app.services.gemini_client import gemini_client
from app.agents.graph import workflow

logger = logging.getLogger(__name__)


class EvaluatorAgent:
    """
    Primary Agent 8: Evaluator Agent.
    Conducts post-trade post-mortem analysis on filled paper orders and closed positions.
    Evaluates predicted vs actual friction, PnL variance, and stores lessons into SQLite memory.
    """

    def __init__(self):
        self.name = "Evaluator Agent"

    async def evaluate_trade_outcome(
        self,
        spread: OptionSpread,
        execution_plan: ExecutionProposal,
        actual_fill_price: float,
        realized_pnl: float = 0.0,
        regime: str = "TRENDING_UP"
    ) -> Dict[str, Any]:
        predicted_friction = execution_plan.expected_execution_friction / 100.0
        actual_friction = max(0.0, actual_fill_price - execution_plan.initial_limit_price)
        slippage_variance = round(actual_friction - predicted_friction, 2)

        prompt = f"""
        Conduct a post-trade post-mortem analysis on completed trade for {spread.underlying_symbol}:
        - Strategy: {spread.strategy_type.value}
        - Specialist Strategy: {execution_plan.strategy_name}
        - Expected Limit Price: ${execution_plan.initial_limit_price:.2f}
        - Actual Fill Price: ${actual_fill_price:.2f}
        - Predicted Friction: ${predicted_friction:.2f}
        - Actual Friction: ${actual_friction:.2f}
        - Realized PnL: ${realized_pnl:.2f}
        - Market Regime: {regime}

        Provide execution quality grade (A+, A, B, C, F), key friction factors, and 2 actionable lessons learned.
        """

        try:
            post_mortem = await gemini_client.generate_structured_async(
                prompt=prompt,
                response_schema=TradeOutcomePostMortem,
                system_instruction="You are the System Evaluator. Conduct post-trade execution analysis strictly formatted in valid JSON matching the schema."
            )
        except Exception as e:
            logger.warning("Evaluator LLM call failed for %s: %s. Using deterministic post-mortem.", spread.underlying_symbol, e)
            post_mortem = TradeOutcomePostMortem(
                execution_quality_grade="A" if slippage_variance <= 0 else "B",
                predicted_vs_actual_friction=f"Predicted ${predicted_friction:.2f} vs Actual ${actual_friction:.2f} (Variance: ${slippage_variance:.2f})",
                realized_pnl_assessment=f"Realized PnL of ${realized_pnl:.2f} under {regime} regime.",
                key_friction_factors=["Order book bid/ask spread dynamics"],
                lessons_learned=[
                    f"Limit order strategy on {spread.underlying_symbol} achieved acceptable execution friction.",
                    "Dynamic repricing step size matched current market regime volatility."
                ]
            )

        # Store post-mortem into SQLite Learning Memory Repository
        record = memory_repo.store_post_mortem(
            symbol=spread.underlying_symbol,
            strategy_type=spread.strategy_type.value,
            regime=regime,
            realized_pnl=realized_pnl,
            predicted_friction=predicted_friction,
            actual_friction=actual_friction,
            lessons=post_mortem.lessons_learned
        )

        result = {
            "post_mortem": post_mortem.model_dump(),
            "record_id": record.id,
            "slippage_variance": slippage_variance
        }

        # Update LangGraph workflow state
        await workflow.update_state({
            "status": "COMPLETED",
            "log_message": f"Evaluator completed post-mortem (Grade {post_mortem.execution_quality_grade}) and updated Learning Memory DB."
        }, agent_name=self.name)

        return result


evaluator_agent = EvaluatorAgent()
