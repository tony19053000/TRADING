import logging
from typing import Dict, Any

from app.models.domain import OptionSpread
from app.models.agent_schemas import StrategyProposalOutput
from app.services.gemini_client import gemini_client

logger = logging.getLogger(__name__)


class OptionsRiskReviewer:
    """
    Sub-Agent 4C: Options Risk Reviewer.
    Audits candidate option spread structure against risk, Greeks, and liquidity boundaries.
    """

    def review_spread_structure(self, spread: OptionSpread) -> StrategyProposalOutput:
        prompt = f"""
        Review candidate {spread.strategy_type.value} on {spread.underlying_symbol}:
        - Expiration: {spread.expiration_date}
        - Long Strike: ${spread.long_contract.strike_price:.2f} (Ask: ${spread.long_contract.ask:.2f})
        - Short Strike: ${spread.short_contract.strike_price:.2f} (Bid: ${spread.short_contract.bid:.2f})
        - Net Debit: ${spread.net_debit:.2f}
        - Max Loss: ${spread.max_loss_per_contract:.2f} | Max Profit: ${spread.max_profit_per_contract:.2f}
        - Break-Even: ${spread.break_even:.2f}
        - Reward-to-Risk: {spread.reward_to_risk_ratio:.2f}

        Audit structure suitability, recommended expiration, target delta parameters, and risk assessment.
        """

        try:
            return gemini_client.generate_structured(
                prompt=prompt,
                response_schema=StrategyProposalOutput,
                system_instruction="You are Sub-Agent 4C: Options Risk Reviewer. Audit option spread structures strictly formatted in valid JSON matching the schema."
            )
        except Exception as e:
            logger.warning("OptionsRiskReviewer LLM call failed for %s: %s. Using fallback.", spread.underlying_symbol, e)
            return StrategyProposalOutput(
                strategy_type=spread.strategy_type,
                recommended_expiration_days=21,
                target_delta_long=spread.long_contract.delta or 0.55,
                target_delta_short=spread.short_contract.delta or 0.30,
                max_acceptable_bid_ask_spread=0.25,
                rationale="Defined risk spread optimizes reward-to-risk ratio within portfolio limits."
            )


options_risk_reviewer = OptionsRiskReviewer()
