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
        market_regime: str,
        candidate_confidence: float = 0.80,
        opportunity_strength: str = "STRONG"
    ) -> CouncilJudgeOutput:
        prompt = f"""
        You are Sub-Agent 3C: Opportunity Judge evaluating {ticker}:
        Market Regime: {market_regime}
        Scout Candidate Baseline: Confidence {candidate_confidence:.2f}, Strength {opportunity_strength}
        Bull Case: {bull_output.thesis} (Bull Confidence: {bull_output.confidence_rating:.2f})
        Critic Risks: {critic_output.identified_risks} (Critic Risk Severity: {critic_output.risk_severity})
        Critic Counter Arguments: {critic_output.counter_arguments}

        Rules:
        - If Scout Candidate Confidence < 0.60 or Strength is WEAK or Market Regime is CHOPPY, you MUST NOT APPROVE. Issue WAIT or REJECT.
        - Only APPROVE if bull evidence convincingly outweighs risks with high conviction.
        - Issue decision: APPROVE, WAIT, or REJECT.
        """

        try:
            res: CouncilJudgeOutput = gemini_client.generate_structured(
                prompt=prompt,
                response_schema=CouncilJudgeOutput,
                system_instruction="You are Sub-Agent 3C: Opportunity Judge. Weigh both cases objectively. Issue an objective evidence-backed decision strictly formatted in valid JSON matching the schema."
            )
            # Deterministic risk gate: Overrule hallucinated APPROVE if candidate confidence is low, strength is WEAK, or risk is HIGH
            if res.decision == CouncilDecisionType.APPROVE:
                if candidate_confidence < 0.50 or opportunity_strength == "WEAK" or critic_output.risk_severity == "HIGH":
                    res.decision = CouncilDecisionType.REJECT
                    res.primary_reason = f"Deterministic Risk Gate Override: Low baseline confidence ({candidate_confidence:.2f}), WEAK opportunity strength, or HIGH risk overruled approval."
                elif candidate_confidence < 0.65 or bull_output.confidence_rating < 0.65 or market_regime.upper() == "CHOPPY":
                    res.decision = CouncilDecisionType.WAIT
                    res.primary_reason = f"Deterministic Risk Gate Override: Moderate confidence ({candidate_confidence:.2f}) or choppy regime requires waiting for confirmation."
            return res
        except Exception as e:
            logger.warning("OpportunityJudge LLM call failed for %s: %s. Using fallback.", ticker, e)
            
            # Deterministic, risk-aware fallback evaluation
            if candidate_confidence < 0.5 or bull_output.confidence_rating < 0.5 or critic_output.risk_severity == "HIGH" or opportunity_strength == "WEAK":
                decision = CouncilDecisionType.REJECT
                reason = f"Fallback safety rule: Candidate confidence ({candidate_confidence:.2f}) too low or critic risk severity ({critic_output.risk_severity}) too high."
            elif candidate_confidence < 0.75 or bull_output.confidence_rating < 0.75 or critic_output.risk_severity == "MEDIUM":
                decision = CouncilDecisionType.WAIT
                reason = f"Fallback safety rule: Moderate confidence ({candidate_confidence:.2f}) with {critic_output.risk_severity} risk warrants waiting for confirmation."
            else:
                decision = CouncilDecisionType.APPROVE
                reason = "Bullish evidence strongly outweighs identified risks under current regime."

            return CouncilJudgeOutput(
                decision=decision,
                primary_reason=reason,
                key_tradeoffs=["Risk bounded vertical spread structure mitigates downside"],
                invalidation_triggers=[f"Price drop below support level on {ticker}"]
            )


opportunity_judge = OpportunityJudge()
