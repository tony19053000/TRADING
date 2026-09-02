import asyncio
import logging
from typing import Dict, Any, Optional

from app.models.domain import OpportunityCandidate, OpportunityDebate, CouncilDecisionType
from app.agents.council.bull_agent import bull_agent
from app.agents.council.critic_agent import critic_agent
from app.agents.council.judge_agent import opportunity_judge
from app.agents.graph import workflow

logger = logging.getLogger(__name__)


class OpportunityCouncilAgent:
    """
    Primary Agent 3: Opportunity Council.
    Supervises Bull Agent (3A), Critic Agent (3B), and Opportunity Judge (3C).
    Conducts adversarial debate and updates workflow graph state.
    """

    def __init__(self):
        self.name = "Opportunity Council"

    async def evaluate_candidate(self, candidate: OpportunityCandidate) -> OpportunityDebate:
        logger.info("Opportunity Council evaluating candidate: %s (%s)", candidate.ticker, candidate.direction.value)

        # 1. Run Sub-Agent 3A (Bull Advocate)
        bull_res = await asyncio.to_thread(
            bull_agent.build_bull_case,
            ticker=candidate.ticker,
            direction=candidate.direction.value,
            price_evidence=candidate.price_evidence,
            news_evidence=candidate.news_evidence
        )

        # 2. Run Sub-Agent 3B (Critic Agent)
        critic_res = await asyncio.to_thread(
            critic_agent.build_critic_case,
            ticker=candidate.ticker,
            direction=candidate.direction.value,
            price_evidence=candidate.price_evidence,
            bull_thesis=bull_res.thesis
        )

        # 3. Run Sub-Agent 3C (Opportunity Judge)
        judge_res = await asyncio.to_thread(
            opportunity_judge.evaluate_debate,
            ticker=candidate.ticker,
            bull_output=bull_res,
            critic_output=critic_res,
            market_regime=candidate.market_regime,
            candidate_confidence=candidate.confidence_score,
            opportunity_strength=candidate.opportunity_strength
        )

        debate_summary = OpportunityDebate(
            opportunity_id=candidate.id,
            bull_case=bull_res.thesis,
            bull_confidence=bull_res.confidence_rating,
            critic_case="; ".join(critic_res.counter_arguments),
            critic_risk_level=critic_res.risk_severity,
            judge_decision=judge_res.decision,
            judge_reasoning=judge_res.primary_reason,
            invalidation_conditions=judge_res.invalidation_triggers
        )

        # Update LangGraph workflow state
        next_status = (
            "STRATEGIZING" if judge_res.decision == CouncilDecisionType.APPROVE
            else "WAITING" if judge_res.decision == CouncilDecisionType.WAIT
            else "REJECTED"
        )

        await workflow.update_state({
            "status": next_status,
            "council_debate": debate_summary.model_dump(),
            "council_decision": judge_res.decision.value,
            "log_message": f"Opportunity Council issued {judge_res.decision.value} for {candidate.ticker}: {judge_res.primary_reason}"
        }, agent_name=self.name)

        return debate_summary


opportunity_council_agent = OpportunityCouncilAgent()
