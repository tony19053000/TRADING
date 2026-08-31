import logging
from app.models.domain import OptionSpread, ExecutionProposal, ExecutionSpecialistType

logger = logging.getLogger(__name__)


class AggressiveExecutionAgent:
    """
    Sub-Agent 6A: Aggressive Execution Agent.
    Prioritizes rapid order execution near ask price to capture momentum before opportunity decays.
    """

    def propose_plan(self, spread: OptionSpread) -> ExecutionProposal:
        initial_price = round(spread.net_debit * 0.98, 2)
        max_price = round(spread.net_debit * 1.03, 2)

        return ExecutionProposal(
            specialist_type=ExecutionSpecialistType.AGGRESSIVE,
            strategy_name="Aggressive Marketable Limit",
            initial_limit_price=initial_price,
            max_acceptable_price=max_price,
            repricing_logic="Step up limit price rapidly by $0.03 every 5 seconds until filled",
            waiting_interval_sec=5,
            cancellation_condition="Cancel if unfilled after 20 seconds or if market moves against position by >2%",
            expected_fill_probability=0.92,
            expected_execution_friction=round(spread.net_debit * 0.04 * 100.0, 2),
            rationale="Aggressive limit strategy maximizes fill probability for high-momentum breakouts."
        )


aggressive_agent = AggressiveExecutionAgent()
