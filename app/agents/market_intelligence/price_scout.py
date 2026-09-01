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

        pct_change = ((price_history[-1] - price_history[0]) / price_history[0] * 100.0) if len(price_history) > 1 and price_history[0] > 0 else 0.0

        prompt = f"""
        Analyze price action for {symbol}:
        - Current Close: ${price_history[-1]:.2f}
        - Total Price Change: {pct_change:+.2f}%
        - Moving Average Trend: {trend_info['trend']} (Short SMA ${trend_info['sma_short']:.2f}, Long SMA ${trend_info['sma_long']:.2f})
        - RSI: {rsi_val:.1f}
        - Annualized Volatility: {vol_val * 100:.1f}%

        Rules:
        - If Total Price Change is negative (<= -1.0%) or Trend is BEARISH or RSI < 40, output direction MUST be BEARISH.
        - If Total Price Change is positive (>= +1.0%) and Trend is BULLISH and RSI > 55, output direction MUST be BULLISH.
        - If Total Price Change is near zero (between -0.5% and +0.5%) or RSI is neutral (45-55) with NEUTRAL trend, output direction MUST be NEUTRAL with momentum_score <= 0.50.
        """

        try:
            res: PriceActionOutput = gemini_client.generate_structured(
                prompt=prompt,
                response_schema=PriceActionOutput,
                system_instruction="You are Sub-Agent 2A: Price Action Scout. Output quantitative price action conclusions strictly formatted in valid JSON matching the schema."
            )
            res.ticker = symbol

            # Deterministic Quant Grounding: Overrule hallucinated signals if hard math contradicts LLM
            if pct_change <= -2.0 or (trend_info["trend"] == "BEARISH" and rsi_val < 45):
                res.direction = SignalDirection.BEARISH
                if res.momentum_score < 0.70:
                    res.momentum_score = 0.80
            elif abs(pct_change) < 0.6 and trend_info["trend"] == "NEUTRAL":
                res.direction = SignalDirection.NEUTRAL
                res.momentum_score = min(res.momentum_score, 0.50)
            elif pct_change >= 2.0 and trend_info["trend"] == "BULLISH" and rsi_val > 55:
                res.direction = SignalDirection.BULLISH

            return res
        except Exception as e:
            logger.warning("PriceActionScout LLM call failed for %s: %s. Using deterministic fallback.", symbol, e)
            direction = (
                SignalDirection.BULLISH if (trend_info["trend"] == "BULLISH" or pct_change > 1.0) and rsi_val > 50
                else SignalDirection.BEARISH if (trend_info["trend"] == "BEARISH" or pct_change < -1.0) and rsi_val < 50
                else SignalDirection.NEUTRAL
            )
            return PriceActionOutput(
                ticker=symbol,
                direction=direction,
                momentum_score=0.75 if direction != SignalDirection.NEUTRAL else 0.45,
                key_drivers=[
                    f"Trend is {trend_info['trend']} (Change: {pct_change:+.2f}%)",
                    f"RSI is {rsi_val:.1f}"
                ]
            )


price_action_scout = PriceActionScout()
