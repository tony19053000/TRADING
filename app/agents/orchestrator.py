import logging
from typing import Dict, Any, Optional
from app.agents.graph import workflow

logger = logging.getLogger(__name__)


class OrchestratorAgent:
    """
    Primary Agent 1: System Orchestrator.
    Manages workflow routing, reacts to rejections/cancels, and routes tasks to specialized agents.
    """

    def __init__(self):
        self.name = "Orchestrator Agent"

    async def start_autopilot(self, watchlist: Optional[list] = None, max_risk: float = 500.00) -> Dict[str, Any]:
        """Initializes and launches the autonomous options trading workflow."""
        config = {
            "max_risk": max_risk,
            "watchlist": watchlist or ["NVDA", "AAPL", "MSFT", "SPY"]
        }
        await workflow.update_state({
            "status": "SCANNING",
            "trading_config": config,
            "log_message": "Autopilot started. Handing off to Market Intelligence Agent."
        }, agent_name=self.name)
        return workflow.get_state()

    async def stop_autopilot(self) -> Dict[str, Any]:
        """Pauses or stops the active workflow."""
        await workflow.update_state({
            "status": "IDLE",
            "log_message": "Autopilot stopped by user."
        }, agent_name=self.name)
        return workflow.get_state()



orchestrator_agent = OrchestratorAgent()
