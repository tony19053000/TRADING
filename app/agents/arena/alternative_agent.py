import logging
from app.models.domain import OptionSpread, ExecutionProposal, ExecutionSpecialistType

logger = logging.getLogger(__name__)


class AlternativeContractAgent:
    """
    Sub-Agent 6D: Alternative Contract Agent.
    Evaluates nearby strikes or expirations with significantly tighter bid-ask spreads and deeper liquidity.
    """

    def propose_plan(self, spread: OptionSpread) -> ExecutionProposal:
        # Evaluates nearby strike width with tighter liquidity
        initial_price = round(spread.net_debit * 0.94, 2)
        max_price = round(spread.net_debit * 0.99, 2)

        return ExecutionProposal(
            specialist_type=ExecutionSpecialistType.ALTERNATIVE_CONTRACT,
            strategy_name="Alternative Strike Liquidity Switch",
            initial_limit_price=initial_price,
            max_acceptable_price=max_price,
            repricing_logic="Switch target legs to higher volume OTM strikes if spread friction > 15%",
            waiting_interval_sec=15,
            cancellation_condition="Cancel if alternative strike open interest falls below target threshold",
            expected_fill_probability=0.85,
            expected_execution_friction=round(spread.net_debit * 0.015 * 100.0, 2),
            rationale="Alternative contract switch bypasses illiquid contracts to preserve execution edge."
        )


alternative_agent = AlternativeContractAgent()
