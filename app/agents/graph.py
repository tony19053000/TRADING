import logging
from typing import Dict, Any, List, Optional, TypedDict
from datetime import datetime, timezone

from app.core.events import event_bus

logger = logging.getLogger(__name__)


class EdgeKeeperState(TypedDict, total=False):
    workflow_id: str
    status: str  # IDLE, SCANNING, DEBATING, STRATEGIZING, SIMULATING, EXECUTING, GUARDIAN, COMPLETED, REJECTED, CANCELLED
    trading_config: Dict[str, Any]
    active_ticker: Optional[str]
    market_data: Optional[Dict[str, Any]]
    opportunity_candidate: Optional[Dict[str, Any]]
    council_debate: Optional[Dict[str, Any]]
    council_decision: Optional[str]
    options_strategy: Optional[Dict[str, Any]]
    risk_approval: Optional[Dict[str, Any]]
    execution_proposals: List[Dict[str, Any]]
    simulation_results: Optional[Dict[str, Any]]
    selected_execution_plan: Optional[Dict[str, Any]]
    alpaca_order: Optional[Dict[str, Any]]
    guardian_status: Optional[Dict[str, Any]]
    digital_twin_result: Optional[Dict[str, Any]]
    logs: List[Dict[str, Any]]


class GraphWorkflow:
    """
    EdgeKeeper LangGraph Agent Workflow Coordinator.
    Manages structured state transitions across all 8 primary application agents.
    """

    def __init__(self):
        self._current_state: EdgeKeeperState = self._create_initial_state()

    def _create_initial_state(self) -> EdgeKeeperState:
        return {
            "workflow_id": f"WF-{int(datetime.now(timezone.utc).timestamp())}",
            "status": "IDLE",
            "trading_config": {"max_risk": 500.0, "watchlist": ["NVDA", "AAPL", "MSFT", "SPY"]},
            "active_ticker": None,
            "market_data": None,
            "opportunity_candidate": None,
            "council_debate": None,
            "council_decision": None,
            "options_strategy": None,
            "risk_approval": None,
            "execution_proposals": [],
            "simulation_results": None,
            "selected_execution_plan": None,
            "alpaca_order": None,
            "guardian_status": None,
            "digital_twin_result": None,
            "logs": []
        }

    def get_state(self) -> EdgeKeeperState:
        return self._current_state

    def reset(self):
        """Reset state for a fresh multi-agent cycle."""
        old_logs = self._current_state.get("logs", [])
        self._current_state = self._create_initial_state()
        self._current_state["logs"] = old_logs


    async def update_state(self, updates: Dict[str, Any], agent_name: str = "Orchestrator"):
        """Update workflow state and publish event to UI subscribers."""
        self._current_state.update(updates)
        timestamp = datetime.now(timezone.utc).isoformat()
        
        log_entry = {
            "timestamp": timestamp,
            "agent_name": agent_name,
            "status": self._current_state.get("status", "RUNNING"),
            "message": updates.get("log_message", f"State updated by {agent_name}")
        }
        
        if "logs" not in self._current_state or not isinstance(self._current_state["logs"], list):
            self._current_state["logs"] = []
        self._current_state["logs"].append(log_entry)

        await event_bus.publish(
            event_type="WORKFLOW_STATE_UPDATE",
            data={
                "workflow_id": self._current_state.get("workflow_id"),
                "status": self._current_state.get("status"),
                "active_ticker": self._current_state.get("active_ticker"),
                "council_decision": self._current_state.get("council_decision"),
                "latest_log": log_entry
            },
            agent_name=agent_name
        )


# Singleton workflow instance
workflow = GraphWorkflow()
