import logging
from app.models.domain import OptionSpread, ExecutionProposal, ExecutionSpecialistType

logger = logging.getLogger(__name__)


class PatientExecutionAgent:
    """
    Sub-Agent 6B: Patient Execution Agent.
    Prioritizes mid-point limit price improvement to minimize execution friction.
    """

    def propose_plan(self, spread: OptionSpread) -> ExecutionProposal:
        initial_price = round(spread.net_debit * 0.90, 2)
        max_price = round(spread.net_debit * 0.96, 2)

        return ExecutionProposal(
            specialist_type=ExecutionSpecialistType.PATIENT,
            strategy_name="Midpoint Price Improvement",
            initial_limit_price=initial_price,
            max_acceptable_price=max_price,
            repricing_logic="Hold limit at bid/ask midpoint; step up by $0.01 every 20 seconds",
            waiting_interval_sec=20,
            cancellation_condition="Abandon trade if unfilled after 90 seconds",
            expected_fill_probability=0.68,
            expected_execution_friction=round(spread.net_debit * 0.01 * 100.0, 2),
            rationale="Patient midpoint limit strategy minimizes execution friction and saves premium."
        )


patient_agent = PatientExecutionAgent()
