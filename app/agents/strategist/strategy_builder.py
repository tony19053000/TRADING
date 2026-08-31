import logging
from typing import List, Dict, Any, Optional

from app.models.domain import OptionSpread, OptionContract, StrategyType, SignalDirection
from app.quant.options_math import calculate_spread_payoff

logger = logging.getLogger(__name__)


class StrategyBuilder:
    """
    Sub-Agent 4B: Strategy Builder.
    Constructs defined-risk Bull Call Spreads or Bear Put Spreads using filtered option contracts.
    """

    def build_vertical_spread(
        self,
        symbol: str,
        direction: SignalDirection,
        contracts: List[OptionContract]
    ) -> OptionSpread:
        if len(contracts) < 2:
            raise ValueError(f"Insufficient contracts ({len(contracts)}) to construct spread for {symbol}")

        if direction == SignalDirection.BULLISH:
            strategy_type = StrategyType.BULL_CALL_SPREAD
            # Buy ATM/ITM Call (lower strike), Sell OTM Call (higher strike)
            long_c = contracts[1]
            short_c = contracts[3] if len(contracts) > 3 else contracts[-1]
        else:
            strategy_type = StrategyType.BEAR_PUT_SPREAD
            # Buy ATM/ITM Put (higher strike), Sell OTM Put (lower strike)
            long_c = contracts[-2] if len(contracts) > 2 else contracts[-1]
            short_c = contracts[0]

        payoff = calculate_spread_payoff(
            strategy_type=strategy_type.value,
            long_strike=long_c.strike_price,
            short_strike=short_c.strike_price,
            long_ask=long_c.ask,
            short_bid=short_c.bid
        )

        return OptionSpread(
            strategy_type=strategy_type,
            underlying_symbol=symbol,
            expiration_date=long_c.expiration_date,
            long_contract=long_c,
            short_contract=short_c,
            spread_width=payoff["spread_width"],
            net_debit=payoff["net_debit"],
            max_loss_per_contract=payoff["max_loss_per_contract"],
            max_profit_per_contract=payoff["max_profit_per_contract"],
            break_even=payoff["break_even"],
            reward_to_risk_ratio=payoff["reward_to_risk_ratio"]
        )


strategy_builder = StrategyBuilder()
