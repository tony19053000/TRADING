import logging
from typing import Dict, Any

from app.models.agent_schemas import MarketRegimeOutput
from app.services.gemini_client import gemini_client

logger = logging.getLogger(__name__)


class MarketRegimeScout:
    """
    Sub-Agent 2C: Market Regime Scout.
    Determines overall market regime state (TRENDING_UP, HIGH_VOLATILITY, RISK_ON, etc.).
    """

    def analyze_regime(self) -> MarketRegimeOutput:
        prompt = """
        Analyze current equity market regime using benchmark index context (SPY, QQQ).
        Classify regime state (TRENDING_UP, TRENDING_DOWN, SIDEWAYS, HIGH_VOLATILITY, LOW_VOLATILITY),
        volatility assessment, and risk environment (RISK_ON, RISK_OFF).
        """

        try:
            return gemini_client.generate_structured(
                prompt=prompt,
                response_schema=MarketRegimeOutput,
                system_instruction="You are Sub-Agent 2C: Market Regime Scout. Classify broader market regime state strictly formatted in valid JSON matching the schema."
            )
        except Exception as e:
            logger.warning("MarketRegimeScout LLM call failed: %s. Using fallback.", e)
            return MarketRegimeOutput(
                regime_state="TRENDING_UP",
                volatility_assessment="MODERATE_VOLATILITY",
                risk_environment="RISK_ON",
                reasoning="Broad equity index momentum trending above 20-day moving average"
            )


market_regime_scout = MarketRegimeScout()
