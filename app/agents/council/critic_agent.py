import logging
from typing import Dict, Any, List

from app.models.agent_schemas import CouncilCriticOutput
from app.services.gemini_client import gemini_client

logger = logging.getLogger(__name__)


class CriticAgent:
    """
    Sub-Agent 3B: Bear / Critic Agent.
    Adversarially challenges the trading thesis, seeking risks, false signals, or reasons to WAIT/REJECT.
    """

    def build_critic_case(self, ticker: str, direction: str, price_evidence: List[str], bull_thesis: str) -> CouncilCriticOutput:
        prompt = f"""
        You are the Critic Agent. Adversarially challenge the proposed trade for {ticker} ({direction}):
        Bull Thesis: {bull_thesis}
        Price Evidence: {price_evidence}

        Identify counter-arguments, volatility/IV risks, event risks, and reasons to REJECT or WAIT.
        Be meaningfully adversarial.
        """

        try:
            return gemini_client.generate_structured(
                prompt=prompt,
                response_schema=CouncilCriticOutput,
                system_instruction="You are Sub-Agent 3B: Critic Agent. Identify all potential failure modes strictly formatted in valid JSON matching the schema."
            )
        except Exception as e:
            logger.warning("CriticAgent LLM call failed for %s: %s. Using fallback.", ticker, e)
            return CouncilCriticOutput(
                counter_arguments=[f"Overbought short-term conditions on {ticker}"],
                identified_risks=["Potential broader market volatility shift", "Implied volatility crush post-catalyst"],
                reasons_to_reject_or_wait=["Wait for price consolidation near support"],
                risk_severity="MEDIUM"
            )


critic_agent = CriticAgent()
