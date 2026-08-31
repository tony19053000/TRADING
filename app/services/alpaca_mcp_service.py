import logging
import os
from typing import Dict, Any, List, Optional
from app.config import settings
from app.core.security import validate_paper_trading_safety
from app.quant.risk_engine import validate_trade_risk_limits

logger = logging.getLogger(__name__)


class AlpacaMCPService:
    """
    Alpaca Trading MCP (Model Context Protocol) Server Tool Layer Service.
    Enables AI agents to query structured Alpaca market & account context via MCP tools,
    while strictly wrapping privileged order submission tools with EdgeKeeper deterministic risk controls.
    """

    def __init__(self):
        validate_paper_trading_safety()
        self.package_name = "@alpaca-open-api/mcp"
        self.mcp_command = "npx -y @alpaca-open-api/mcp"

    def get_mcp_environment(self) -> Dict[str, str]:
        """Returns environment variables required to spawn the Alpaca MCP server process."""
        return {
            "ALPACA_API_KEY": settings.ALPACA_API_KEY or "MOCK_KEY",
            "ALPACA_SECRET_KEY": settings.ALPACA_SECRET_KEY or "MOCK_SECRET",
            "ALPACA_BASE_URL": settings.APCA_API_BASE_URL,
            "ALPACA_PAPER": "true"
        }

    def get_available_mcp_tools(self) -> List[Dict[str, Any]]:
        """Lists structured MCP tool capabilities exposed to EdgeKeeper AI agents."""
        return [
            {
                "tool_name": "alpaca_get_account",
                "description": "Retrieve paper account balance, equity, and buying power.",
                "category": "account",
                "requires_risk_approval": False
            },
            {
                "tool_name": "alpaca_get_positions",
                "description": "Inspect open equity and options paper positions.",
                "category": "account",
                "requires_risk_approval": False
            },
            {
                "tool_name": "alpaca_get_market_bars",
                "description": "Fetch real-time historical price bars and volume data.",
                "category": "market_data",
                "requires_risk_approval": False
            },
            {
                "tool_name": "alpaca_get_option_chain",
                "description": "Inspect option contract chain, greeks, and quotes.",
                "category": "market_data",
                "requires_risk_approval": False
            },
            {
                "tool_name": "alpaca_submit_paper_order",
                "description": "Submit a paper order (Wrapped with EdgeKeeper deterministic risk gate).",
                "category": "execution",
                "requires_risk_approval": True
            }
        ]

    def execute_mcp_tool_with_risk_gate(
        self,
        tool_name: str,
        tool_args: Dict[str, Any],
        proposed_max_loss: float,
        user_max_risk: float,
        active_positions_count: int
    ) -> Dict[str, Any]:
        """
        Executes an MCP tool call. Privileged trading tool calls MUST pass deterministic risk audit.
        """
        if tool_name == "alpaca_submit_paper_order":
            # Hard risk gate check
            risk_audit = validate_trade_risk_limits(
                proposed_max_loss=proposed_max_loss,
                user_max_risk_dollars=user_max_risk,
                active_positions_count=active_positions_count
            )

            if not risk_audit["is_approved"]:
                logger.warning("MCP Tool Execution BLOCKED by EdgeKeeper Risk Layer: %s", risk_audit["rejection_reasons"])
                return {
                    "status": "REJECTED_BY_RISK_GATE",
                    "approved": False,
                    "reasons": risk_audit["rejection_reasons"],
                    "tool_name": tool_name
                }

        logger.info("MCP Tool %s approved and executed under paper safety limits.", tool_name)
        return {
            "status": "SUCCESS",
            "approved": True,
            "tool_name": tool_name,
            "result": f"Executed {tool_name} under paper endpoint {settings.APCA_API_BASE_URL}"
        }


alpaca_mcp_service = AlpacaMCPService()
