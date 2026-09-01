import logging
from typing import Dict, Any, List

from app.models.agent_schemas import CouncilBullOutput
from app.services.gemini_client import gemini_client

logger = logging.getLogger(__name__)


class BullAgent:
    """
    Sub-Agent 3A: Bull / Advocate Agent.
    Builds the strongest evidence-backed case FOR a proposed trade opportunity.
    """

    def build_bull_case(self, ticker: str, direction: str, price_evidence: List[str], news_evidence: List[str]) -> CouncilBullOutput:
        prompt = f"""
        You are the Bull Advocate Agent. Build the strongest evidence-backed case FOR trading {ticker} ({direction}):
        Price Evidence: {price_evidence}
        News/Market Evidence: {news_evidence}

        Quantify confidence rating (0.0 to 1.0), identify catalysts, and summarize thesis.
        Do not invent unsupported facts.
        """

        try:
            return gemini_client.generate_structured(
                prompt=prompt,
                response_schema=CouncilBullOutput,
                system_instruction="You are Sub-Agent 3A: Bull Advocate Agent. Build an optimistic, evidence-based thesis strictly formatted in valid JSON matching the schema."
            )
        except Exception as e:
            logger.warning("BullAgent LLM call failed for %s: %s. Using fallback.", ticker, e)
            conf = 0.35 if direction.upper() == "NEUTRAL" else 0.85
            return CouncilBullOutput(
                thesis=f"Bullish scenario analysis for {ticker} under {direction} signal.",
                catalysts=[f"Volume and momentum monitoring on {ticker}"],
                supporting_evidence=price_evidence + news_evidence,
                confidence_rating=conf
            )


bull_agent = BullAgent()
