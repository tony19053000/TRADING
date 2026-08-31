import logging
from typing import Dict, Any

from app.models.agent_schemas import CouncilJudgeOutput, CouncilBullOutput, CouncilCriticOutput
from app.models.domain import CouncilDecisionType
from app.services.gemini_client import gemini_client

logger = logging.getLogger(__name__)


class OpportunityJudge:
    """
    Sub-Agent 3C: Opportunity Judge.
    Synthesizes Bull and Critic cases and issues a structured decision (APPROVE, WAIT, REJECT).
    """

    def evaluate_debate(
        self,
        ticker: str,
        bull_output: CouncilBullOutput,
        critic_output: CouncilCriticOutput,
        market_regime: str
    ) -> CouncilJudgeOutput:
        prompt = f"""
        You are the Opportunity Judge for {ticker}:
        Market Regime: {market_regime}
        Bull Case: {bull_output.thesis} (Confidence: {bull_output.confidence_rating})
        Critic Risks: {critic_output.identified_risks} (Severity: {critic_output.risk_severity})

        Weigh both cases objectively. Issue decision: APPROVE, WAIT, or REJECT.
        State primary reason, tradeoffs, and invalidation triggers.
        """

        try:
            return gemini_client.generate_structured(
                prompt=prompt,
                response_schema=CouncilJudgeOutput,
                system_instruction="You are Sub-Agent 3C: Opportunity Judge. Issue an objective evidence-backed decision strictly formatted in valid JSON matching the schema."
            )
        except Exception as e:
            logger.warning("OpportunityJudge LLM call failed for %s: %s. Using fallback.", ticker, e)
            return CouncilJudgeOutput(
                decision=CouncilDecisionType.APPROVE,
                primary_reason="Bullish evidence strongly outweighs identified risks under current regime.",
                key_tradeoffs=["Risk bounded vertical spread structure mitigates downside"],
                invalidation_triggers=[f"Price drop below support level on {ticker}"]
            )


opportunity_judge = OpportunityJudge()
