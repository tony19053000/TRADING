import logging
from typing import Dict, Any, List

from app.models.agent_schemas import PriceActionOutput
from app.models.domain import SignalDirection
from app.quant.indicators import (
    calculate_moving_average_trend,
    calculate_rsi,
    calculate_historical_volatility
)
from app.services.gemini_client import gemini_client

logger = logging.getLogger(__name__)


class PriceActionScout:
    """
    Sub-Agent 2A: Price Action Scout.
    Analyzes price action, volume, and quantitative momentum indicators.
    """

    def analyze_symbol(self, symbol: str, price_history: List[float]) -> PriceActionOutput:
        trend_info = calculate_moving_average_trend(price_history)
        rsi_val = calculate_rsi(price_history)
        vol_val = calculate_historical_volatility(price_history)

        prompt = f"""
        Analyze price action for {symbol}:
        - Current Close: ${price_history[-1]:.2f}
        - Moving Average Trend: {trend_info['trend']} (Short SMA ${trend_info['sma_short']:.2f}, Long SMA ${trend_info['sma_long']:.2f})
        - RSI (14): {rsi_val}
        - Annualized Volatility: {vol_val * 100:.1f}%

        Identify directional momentum, momentum score (0.0 to 1.0), and key price action drivers.
        """

        try:
            res = gemini_client.generate_structured(
                prompt=prompt,
                response_schema=PriceActionOutput,
                system_instruction="You are Sub-Agent 2A: Price Action Scout. Output quantitative price action conclusions strictly formatted in valid JSON matching the schema."
            )
            res.ticker = symbol
            return res
        except Exception as e:

            logger.warning("PriceActionScout LLM call failed for %s: %s. Using deterministic fallback.", symbol, e)
            direction = (
                SignalDirection.BULLISH if trend_info["trend"] == "BULLISH" and rsi_val > 50
                else SignalDirection.BEARISH if trend_info["trend"] == "BEARISH" and rsi_val < 50
                else SignalDirection.NEUTRAL
            )
            return PriceActionOutput(
                ticker=symbol,
                direction=direction,
                momentum_score=0.75 if direction != SignalDirection.NEUTRAL else 0.50,
                key_drivers=[
                    f"Trend is {trend_info['trend']}",
                    f"RSI is {rsi_val:.1f}"
                ]
            )


price_action_scout = PriceActionScout()
