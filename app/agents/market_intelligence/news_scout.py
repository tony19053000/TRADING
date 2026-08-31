import logging
from typing import Dict, Any

from app.models.agent_schemas import NewsScoutOutput
from app.services.gemini_client import gemini_client

logger = logging.getLogger(__name__)


class NewsScout:
    """
    Sub-Agent 2B: News / Event Scout.
    Inspects company and macro news context to support or contradict price signals.
    """

    def analyze_news_context(self, symbol: str) -> NewsScoutOutput:
        prompt = f"""
        Inspect recent news and material market context for {symbol}.
        Determine sentiment (POSITIVE, NEGATIVE, NEUTRAL), list material events, and supporting facts.
        Do not fabricate unverified news facts.
        """

        try:
            return gemini_client.generate_structured(
                prompt=prompt,
                response_schema=NewsScoutOutput,
                system_instruction="You are Sub-Agent 2B: News/Event Scout. Provide accurate news context analysis strictly formatted in valid JSON matching the schema."
            )
        except Exception as e:
            logger.warning("NewsScout LLM call failed for %s: %s. Using fallback.", symbol, e)
            res = gemini_client.generate_structured(
                prompt=prompt,
                response_schema=NewsScoutOutput
            )
            res.ticker = symbol
            return res



news_scout = NewsScout()
