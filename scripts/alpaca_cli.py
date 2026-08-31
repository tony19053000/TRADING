#!/usr/bin/env python3
"""
EDGEKEEPER: Alpaca CLI Operational Development & Verification Tool
Supports developer health checks, paper account verification, market data inspection,
position/order auditing, and sponsor tool smoke testing.
"""
import sys
import os
import argparse
import json
import logging

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.config import settings
from app.core.security import validate_paper_trading_safety
from app.services.alpaca_adapter import alpaca_adapter
from app.services.alpaca_mcp_service import alpaca_mcp_service

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("alpaca-cli")


def cmd_status(args):
    """Verify paper trading safety & API key configuration."""
    validate_paper_trading_safety()
    acct = alpaca_adapter.get_account_summary()
    print("\n==================================================")
    print("  EDGEKEEPER: ALPACA PAPER TRADING STATUS AUDIT   ")
    print("==================================================")
    print(f"Target Base URL     : {settings.APCA_API_BASE_URL}")
    print(f"Paper Safety Check  : PASSED (PAPER_TRADING_ONLY=True)")
    print(f"Alpaca Configured   : {alpaca_adapter.is_configured}")
    print(f"Account Number      : {acct.get('account_number')}")
    print(f"Account Status      : {acct.get('status')}")
    print(f"Portfolio Value ($) : ${acct.get('portfolio_value'):,.2f}")
    print(f"Cash Balance ($)    : ${acct.get('cash'):,.2f}")
    print(f"Buying Power ($)    : ${acct.get('buying_power'):,.2f}")
    print("==================================================\n")


def cmd_account(args):
    """Output structured JSON account information."""
    acct = alpaca_adapter.get_account_summary()
    print(json.dumps(acct, indent=2))


def cmd_positions(args):
    """Output active positions."""
    positions = alpaca_adapter.get_positions()
    print(f"\n--- Active Open Positions ({len(positions)}) ---")
    print(json.dumps(positions, indent=2))


def cmd_orders(args):
    """Output active paper orders."""
    from app.services.order_execution_service import order_execution_service
    orders = order_execution_service.get_all_orders()
    print(f"\n--- Open & Recent Paper Orders ({len(orders)}) ---")
    print(json.dumps(orders, indent=2))


def cmd_market(args):
    """Fetch market bars snapshot for a symbol."""
    symbol = args.symbol.upper()
    bars = alpaca_adapter.get_latest_bars([symbol])
    print(f"\n--- Recent Market Bars Snapshot [{symbol}] ---")
    print(json.dumps(bars, indent=2))



def cmd_mcp_check(args):
    """Verify Alpaca MCP Server tool layer setup."""
    tools = alpaca_mcp_service.get_available_mcp_tools()
    env = alpaca_mcp_service.get_mcp_environment()
    print("\n==================================================")
    print("  ALPACA MCP SERVER TOOL LAYER VERIFICATION       ")
    print("==================================================")
    print(f"MCP Package      : {alpaca_mcp_service.package_name}")
    print(f"MCP Target URL   : {env['ALPACA_BASE_URL']}")
    print(f"MCP Paper Mode   : {env['ALPACA_PAPER']}")
    print(f"Exposed Tools ({len(tools)}):")
    for t in tools:
        print(f"  - [{t['tool_name']}] ({t['category']}) - Risk Wrapped: {t['requires_risk_approval']}")
    print("==================================================\n")


def main():
    parser = argparse.ArgumentParser(description="EdgeKeeper Alpaca Operational Developer CLI")
    subparsers = parser.add_subparsers(dest="command", help="Operational Subcommands")

    subparsers.add_parser("status", help="Verify paper trading safety & connectivity")
    subparsers.add_parser("account", help="Print account details as JSON")
    subparsers.add_parser("positions", help="Inspect open portfolio positions")
    subparsers.add_parser("orders", help="Inspect open and recent orders")
    subparsers.add_parser("mcp-check", help="Verify Alpaca MCP server tool layer configuration")

    market_parser = subparsers.add_parser("market", help="Fetch market bar snapshot for a symbol")
    market_parser.add_argument("symbol", type=str, help="Stock ticker symbol (e.g. NVDA, AAPL)")

    args = parser.parse_args()

    if args.command == "status" or args.command is None:
        cmd_status(args)
    elif args.command == "account":
        cmd_account(args)
    elif args.command == "positions":
        cmd_positions(args)
    elif args.command == "orders":
        cmd_orders(args)
    elif args.command == "market":
        cmd_market(args)
    elif args.command == "mcp-check":
        cmd_mcp_check(args)


if __name__ == "__main__":
    main()
