import pytest
from unittest.mock import patch

from app.core.security import validate_paper_trading_safety
from app.services.gemini_client import gemini_client
from app.models.agent_schemas import MarketRegimeOutput
from app.agents.market_intelligence.scout_coordinator import market_intelligence_agent
from app.agents.portfolio.capital_allocator import capital_allocator
from app.quant.risk_engine import validate_trade_risk_limits


def test_non_paper_trading_safety_rejection():
    with patch("app.core.security.settings.APCA_API_BASE_URL", "https://api.alpaca.markets"):
        with pytest.raises(RuntimeError, match="CRITICAL SAFETY BLOCK"):
            validate_paper_trading_safety()


def test_gemini_client_fallback_resilience():
    # Force client to None or mock failing client to test deterministic fallback
    with patch.object(gemini_client, "_client", None):
        res = gemini_client.generate_structured(
            prompt="Analyze market regime",
            response_schema=MarketRegimeOutput
        )
        assert isinstance(res, MarketRegimeOutput)
        assert res.regime_state in ["TRENDING_UP", "TRENDING_DOWN", "SIDEWAYS", "HIGH_VOLATILITY"]


@pytest.mark.asyncio
async def test_missing_market_data_resilience():
    # Test scanner behavior with non-existent symbol
    candidates = await market_intelligence_agent.scan_watchlist(["UNKNOWN_SYMBOL_999"])
    assert isinstance(candidates, list)


def test_invalid_option_spread_input():
    # Negative risk cap or zero loss per contract returns 0 contracts
    alloc = capital_allocator.allocate_position(max_loss_per_contract=0.0, user_max_risk_dollars=500.0)
    assert alloc["recommended_contracts"] == 0
    assert alloc["is_valid"] is False


def test_risk_ceiling_breach_rejection():
    res = validate_trade_risk_limits(
        proposed_max_loss=750.0,
        user_max_risk_dollars=500.0,
        active_positions_count=2
    )
    assert res["is_approved"] is False
    assert len(res["rejection_reasons"]) > 0
