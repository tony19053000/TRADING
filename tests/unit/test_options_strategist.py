import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.agents.strategist.contract_scout import contract_scout
from app.agents.strategist.strategy_builder import strategy_builder
from app.agents.strategist.risk_reviewer import options_risk_reviewer
from app.agents.strategist.strategist_coordinator import options_strategist_agent
from app.models.domain import OptionContract, OptionSpread, SignalDirection, StrategyType
from app.models.agent_schemas import StrategyProposalOutput

client = TestClient(app)


def test_contract_scout_filtering():
    contracts = contract_scout.filter_usable_contracts("NVDA", "call")
    assert isinstance(contracts, list)
    assert len(contracts) > 0
    for c in contracts:
        assert c.option_type == "call"
        assert c.bid <= c.ask


def test_strategy_builder_bull_call():
    contracts = contract_scout.filter_usable_contracts("NVDA", "call")
    spread = strategy_builder.build_vertical_spread("NVDA", SignalDirection.BULLISH, contracts)
    assert isinstance(spread, OptionSpread)
    assert spread.strategy_type == StrategyType.BULL_CALL_SPREAD
    assert spread.underlying_symbol == "NVDA"
    assert spread.long_contract.strike_price <= spread.short_contract.strike_price
    assert spread.net_debit > 0
    assert spread.max_loss_per_contract > 0


def test_options_risk_reviewer():
    contracts = contract_scout.filter_usable_contracts("NVDA", "call")
    spread = strategy_builder.build_vertical_spread("NVDA", SignalDirection.BULLISH, contracts)
    review = options_risk_reviewer.review_spread_structure(spread)
    assert isinstance(review, StrategyProposalOutput)
    assert review.recommended_expiration_days > 0


@pytest.mark.asyncio
async def test_options_strategist_coordinator():
    spread = await options_strategist_agent.construct_strategy("NVDA", SignalDirection.BULLISH)
    assert isinstance(spread, OptionSpread)
    assert spread.underlying_symbol == "NVDA"


def test_strategist_api_endpoint():
    response = client.post("/api/strategist/build-strategy", json={"symbol": "AAPL", "direction": "BULLISH"})
    assert response.status_code == 200
    data = response.json()
    assert data["underlying_symbol"] == "AAPL"
    assert data["strategy_type"] == "BULL_CALL_SPREAD"
    assert "net_debit" in data
