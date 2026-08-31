import pytest
from unittest.mock import patch

from app.core.security import validate_paper_trading_safety
from app.services.alpaca_adapter import alpaca_adapter
from app.services.alpaca_mcp_service import alpaca_mcp_service
from app.config import settings


def test_alpaca_paper_account_recognition():
    validate_paper_trading_safety()
    acct = alpaca_adapter.get_account_summary()
    assert acct["is_paper"] is True
    assert acct["status"] in ["ACTIVE", "AccountStatus.ACTIVE"]
    assert acct["buying_power"] > 0.0


def test_alpaca_trading_api_connectivity_and_data():
    bars = alpaca_adapter.get_latest_bars(["NVDA"])
    assert isinstance(bars, dict)
    assert "NVDA" in bars
    assert "close" in bars["NVDA"]
    assert bars["NVDA"]["close"] > 0.0


def test_alpaca_mcp_server_tool_layer_configuration():
    tools = alpaca_mcp_service.get_available_mcp_tools()
    assert isinstance(tools, list)
    assert len(tools) >= 5

    env = alpaca_mcp_service.get_mcp_environment()
    assert env["ALPACA_BASE_URL"] == settings.APCA_API_BASE_URL
    assert env["ALPACA_PAPER"] == "true"


def test_alpaca_mcp_risk_gate_wrapper_enforcement():
    # Attempt privileged order tool execution with max loss exceeding user ceiling
    res = alpaca_mcp_service.execute_mcp_tool_with_risk_gate(
        tool_name="alpaca_submit_paper_order",
        tool_args={"symbol": "NVDA"},
        proposed_max_loss=800.0,
        user_max_risk=500.0,
        active_positions_count=1
    )
    assert res["status"] == "REJECTED_BY_RISK_GATE"
    assert res["approved"] is False


def test_alpaca_paper_safety_rejection_on_live_url():
    with patch("app.core.security.settings.APCA_API_BASE_URL", "https://api.alpaca.markets"):
        with pytest.raises(RuntimeError, match="CRITICAL SAFETY BLOCK"):
            validate_paper_trading_safety()
