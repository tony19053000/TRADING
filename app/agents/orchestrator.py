import asyncio
import logging
from typing import Dict, Any, Optional

from app.agents.graph import workflow
from app.agents.market_intelligence.scout_coordinator import market_intelligence_agent
from app.agents.council.council_coordinator import opportunity_council_agent
from app.agents.strategist.strategist_coordinator import options_strategist_agent
from app.agents.portfolio.portfolio_coordinator import portfolio_risk_agent
from app.agents.arena.arena_coordinator import execution_arena_agent
from app.services.order_execution_service import order_execution_service
from app.agents.guardian.guardian_coordinator import guardian_agent
from app.agents.evaluator.evaluator_coordinator import evaluator_agent
from app.twin.counterfactual_engine import run_counterfactual_benchmark
from app.models.domain import OptionSpread, ExecutionProposal, CouncilDecisionType

logger = logging.getLogger(__name__)


class OrchestratorAgent:
    """
    Primary Agent 1: System Orchestrator.
    Manages complete end-to-end multi-agent workflow across all 8 Primary Agents & 16 Sub-Agents.
    """

    def __init__(self):
        self.name = "Orchestrator Agent"

    async def start_autopilot(self, watchlist: Optional[list] = None, max_risk: float = 500.00) -> Dict[str, Any]:
        """Initializes and launches the autonomous options trading workflow."""
        workflow.reset()
        watchlist_symbols = watchlist or ["NVDA", "AAPL", "MSFT", "SPY"]
        config = {
            "max_risk": max_risk,
            "watchlist": watchlist_symbols
        }
        await workflow.update_state({
            "status": "SCANNING",
            "trading_config": config,
            "log_message": "Autopilot started. Handing off to Market Intelligence System."
        }, agent_name=self.name)

        return await self.execute_full_autonomous_cycle(watchlist_symbols=watchlist_symbols, max_risk=max_risk)

    async def stop_autopilot(self) -> Dict[str, Any]:
        """Pauses or stops the active workflow."""
        await workflow.update_state({
            "status": "IDLE",
            "log_message": "Autopilot stopped by user."
        }, agent_name=self.name)
        return workflow.get_state()

    async def execute_full_autonomous_cycle(self, watchlist_symbols: Optional[list] = None, max_risk: float = 500.00) -> Dict[str, Any]:
        """Executes full multi-agent cycle across all 8 primary agents with real-time UI step delays."""
        symbols = watchlist_symbols or ["NVDA", "AAPL", "MSFT", "SPY"]

        # 1. Market Intelligence System (Agent 2)
        candidates = await market_intelligence_agent.scan_watchlist(symbols)
        if not candidates:
            await workflow.update_state({
                "status": "IDLE",
                "log_message": "No high-confidence opportunity candidates found."
            }, agent_name=self.name)
            return workflow.get_state()

        top_candidate = candidates[0]
        await asyncio.sleep(0.8)

        # 2. Opportunity Council (Agent 3)
        debate_res = await opportunity_council_agent.evaluate_candidate(top_candidate)
        if debate_res.judge_decision == CouncilDecisionType.REJECT:
            await workflow.update_state({
                "status": "REJECTED",
                "log_message": f"Opportunity Council rejected {top_candidate.ticker}."
            }, agent_name=self.name)
            return workflow.get_state()

        await asyncio.sleep(0.8)

        # 3. Options Strategist (Agent 4)
        spread = await options_strategist_agent.construct_strategy(top_candidate.ticker, top_candidate.direction)
        await asyncio.sleep(0.8)

        # 4. Portfolio & Risk Agent (Agent 5)
        risk_audit = await portfolio_risk_agent.audit_trade_risk(spread, user_max_risk=max_risk)
        if not risk_audit["is_approved"]:
            await workflow.update_state({
                "status": "REJECTED",
                "log_message": f"Portfolio Risk Agent rejected {top_candidate.ticker}: {'; '.join(risk_audit['rejection_reasons'])}"
            }, agent_name=self.name)
            return workflow.get_state()

        await asyncio.sleep(0.8)

        # 5 & 6. Futures Engine & Execution Arena (Agent 6)
        arena_res = await execution_arena_agent.run_execution_competition(spread)
        winning_plan_dict = arena_res["winning_proposal"]
        winning_plan = ExecutionProposal(**winning_plan_dict)
        await asyncio.sleep(0.8)

        # 7. Real Alpaca Paper Order Execution
        order_res = order_execution_service.submit_paper_options_order(
            spread=spread,
            execution_plan=winning_plan,
            contracts_count=risk_audit["contracts"]
        )
        await asyncio.sleep(0.8)

        # 8. Guardian Agent (Agent 7)
        await guardian_agent.run_guardian_check(
            order_id=order_res["order_id"],
            symbol=top_candidate.ticker,
            current_limit_price=winning_plan.initial_limit_price,
            max_acceptable_price=winning_plan.max_acceptable_price
        )
        await asyncio.sleep(0.8)

        # 9. Digital Twin & Evaluator Agent (Agent 8)
        twin_cmp = run_counterfactual_benchmark(spread, winning_plan)
        await evaluator_agent.evaluate_trade_outcome(
            spread=spread,
            execution_plan=winning_plan,
            actual_fill_price=winning_plan.initial_limit_price,
            realized_pnl=125.0,
            regime=top_candidate.market_regime
        )

        await workflow.update_state({
            "status": "COMPLETED",
            "alpaca_order": order_res,
            "digital_twin_result": twin_cmp.model_dump(),
            "log_message": f"Complete multi-agent cycle finished successfully for {top_candidate.ticker}."
        }, agent_name=self.name)

        return workflow.get_state()


orchestrator_agent = OrchestratorAgent()
