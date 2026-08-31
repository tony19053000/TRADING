import logging
from app.models.domain import OptionSpread, ExecutionProposal, ExecutionSpecialistType

logger = logging.getLogger(__name__)


class AdaptiveExecutionAgent:
    """
    Sub-Agent 6C: Adaptive Execution Agent.
    Dynamic repricing strategy starting patient, adapting aggressively if market momentum accelerates.
    """

    def propose_plan(self, spread: OptionSpread) -> ExecutionProposal:
        initial_price = round(spread.net_debit * 0.93, 2)
        max_price = round(spread.net_debit * 1.01, 2)

        return ExecutionProposal(
            specialist_type=ExecutionSpecialistType.ADAPTIVE,
            strategy_name="Adaptive Dynamic Repricing",
            initial_limit_price=initial_price,
            max_acceptable_price=max_price,
            repricing_logic="Start at midpoint; adapt step size dynamically based on order book spread",
            waiting_interval_sec=10,
            cancellation_condition="Cancel if thesis invalidates or unfilled after 60 seconds",
            expected_fill_probability=0.88,
            expected_execution_friction=round(spread.net_debit * 0.02 * 100.0, 2),
            rationale="Adaptive repricing balances entry quality and fill probability across volatile regimes."
        )


adaptive_agent = AdaptiveExecutionAgent()
