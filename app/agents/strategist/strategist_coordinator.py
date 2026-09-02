import asyncio
import logging
from typing import Dict, Any, Optional

from app.models.domain import OptionSpread, SignalDirection
from app.agents.strategist.contract_scout import contract_scout
from app.agents.strategist.strategy_builder import strategy_builder
from app.agents.strategist.risk_reviewer import options_risk_reviewer
from app.agents.graph import workflow

logger = logging.getLogger(__name__)


class OptionsStrategistAgent:
    """
    Primary Agent 4: Options Strategist Agent.
    Supervises Contract Scout (4A), Strategy Builder (4B), and Options Risk Reviewer (4C).
    Converts approved directional thesis into a defined-risk vertical options spread structure.
    """

    def __init__(self):
        self.name = "Options Strategist"

    async def construct_strategy(self, symbol: str, direction: SignalDirection) -> OptionSpread:
        logger.info("Options Strategist constructing strategy for %s (%s)", symbol, direction.value)

        # 1. Run Sub-Agent 4A (Contract Scout)
        opt_type = "call" if direction == SignalDirection.BULLISH else "put"
        usable_contracts = await asyncio.to_thread(contract_scout.filter_usable_contracts, symbol, option_type=opt_type)

        # 2. Run Sub-Agent 4B (Strategy Builder)
        spread = await asyncio.to_thread(strategy_builder.build_vertical_spread, symbol, direction, usable_contracts)

        # 3. Run Sub-Agent 4C (Options Risk Reviewer)
        risk_review = await asyncio.to_thread(options_risk_reviewer.review_spread_structure, spread)

        # Update LangGraph state
        await workflow.update_state({
            "status": "SIMULATING",
            "options_strategy": spread.model_dump(),
            "log_message": (
                f"Options Strategist constructed {spread.strategy_type.value} on {symbol}: "
                f"Long {spread.long_contract.strike_price} / Short {spread.short_contract.strike_price} "
                f"(Net Debit ${spread.net_debit:.2f}, Max Loss ${spread.max_loss_per_contract:.2f})."
            )
        }, agent_name=self.name)

        return spread


options_strategist_agent = OptionsStrategistAgent()
