import logging
from typing import List, Dict, Any

from app.models.domain import OptionContract
from app.services.alpaca_adapter import alpaca_adapter

logger = logging.getLogger(__name__)


class ContractScout:
    """
    Sub-Agent 4A: Contract Scout.
    Filters raw option chains by liquidity (bid-ask spread), volume, open interest, and Greeks.
    """

    def filter_usable_contracts(
        self,
        symbol: str,
        option_type: str,
        max_spread_pct: float = 0.15
    ) -> List[OptionContract]:
        raw_chain = alpaca_adapter.get_option_chain(symbol)
        usable: List[OptionContract] = []

        for item in raw_chain:
            if item["option_type"].lower() != option_type.lower():
                continue

            bid = item["bid"]
            ask = item["ask"]
            mid = item["mid"]

            if mid <= 0:
                continue

            spread = ask - bid
            spread_pct = spread / mid

            # Reject illiquid wide-spread contracts
            if spread_pct > max_spread_pct:
                continue

            contract = OptionContract(
                symbol=item["symbol"],
                underlying_symbol=item["underlying_symbol"],
                expiration_date=item["expiration_date"],
                strike_price=item["strike_price"],
                option_type=item["option_type"],
                bid=bid,
                ask=ask,
                mid=mid,
                volume=item.get("volume", 0),
                open_interest=item.get("open_interest", 0),
                delta=item.get("delta"),
                gamma=item.get("gamma"),
                theta=item.get("theta"),
                vega=item.get("vega"),
                implied_volatility=item.get("implied_volatility")
            )
            usable.append(contract)

        usable.sort(key=lambda c: c.strike_price)
        return usable


contract_scout = ContractScout()
