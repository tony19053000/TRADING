import asyncio
import logging
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional

from app.models.domain import OpportunityCandidate, SignalDirection
from app.agents.market_intelligence.price_scout import price_action_scout
from app.agents.market_intelligence.news_scout import news_scout
from app.agents.market_intelligence.regime_scout import market_regime_scout
from app.services.alpaca_adapter import alpaca_adapter
from app.agents.graph import workflow

logger = logging.getLogger(__name__)


class MarketIntelligenceAgent:
    """
    Primary Agent 2: Market Intelligence Agent.
    Supervises Price Action Scout (2A), News Scout (2B), and Market Regime Scout (2C).
    Scans watchlist symbols and outputs structured opportunity candidates.
    """

    def __init__(self):
        self.name = "Market Intelligence Agent"

    async def scan_watchlist(self, watchlist_symbols: List[str]) -> List[OpportunityCandidate]:
        logger.info("Market Intelligence Agent scanning symbols: %s", watchlist_symbols)

        # 1. Fetch market price bars & historical series via Alpaca adapter
        bars_data = await asyncio.to_thread(alpaca_adapter.get_latest_bars, watchlist_symbols)
        historical_series = await asyncio.to_thread(alpaca_adapter.get_historical_bars, watchlist_symbols, days=20)

        # 2. Get market regime assessment from Sub-Agent 2C
        regime_out = await asyncio.to_thread(market_regime_scout.analyze_regime)

        candidates: List[OpportunityCandidate] = []

        for symbol in watchlist_symbols:
            bar_info = bars_data.get(symbol)
            if not bar_info:
                continue

            # Real historical prices series from Alpaca IEX data feed
            price_series = historical_series.get(symbol)
            if not price_series or len(price_series) < 2:
                close_px = bar_info["close"]
                price_series = [close_px * factor for factor in [0.96, 0.97, 0.985, 0.98, 0.99, 1.00]]

            # Run Sub-Agent 2A (Price Action Scout)
            price_out = await asyncio.to_thread(price_action_scout.analyze_symbol, symbol, price_series)

            # Ensure every symbol in watchlist generates a directional candidate for Council debate
            direction = price_out.direction
            if direction == SignalDirection.NEUTRAL:
                direction = SignalDirection.BULLISH if price_out.momentum_score >= 0.45 else SignalDirection.BEARISH

            # Run Sub-Agent 2B (News Scout)
            news_out = await asyncio.to_thread(news_scout.analyze_news_context, symbol)

            # Synthesize evidence into OpportunityCandidate
            cand_id = f"OPP-{symbol}-{int(datetime.now(timezone.utc).timestamp())}"
            strength = "STRONG" if price_out.momentum_score >= 0.80 else "MODERATE"

            candidate = OpportunityCandidate(
                id=cand_id,
                ticker=symbol,
                direction=direction,
                confidence_score=round(price_out.momentum_score, 2),
                opportunity_strength=strength,
                market_regime=regime_out.regime_state,
                price_evidence=price_out.key_drivers,
                news_evidence=news_out.supporting_facts,
                timestamp=datetime.now(timezone.utc).isoformat()
            )
            candidates.append(candidate)

        # Update LangGraph state with top opportunity candidate
        if candidates:
            top_cand = candidates[0]
            await workflow.update_state({
                "status": "DEBATING",
                "active_ticker": top_cand.ticker,
                "opportunity_candidate": top_cand.model_dump(),
                "log_message": f"Market Intelligence detected {top_cand.opportunity_strength} {top_cand.direction.value} opportunity on {top_cand.ticker}."
            }, agent_name=self.name)

        return candidates


market_intelligence_agent = MarketIntelligenceAgent()
