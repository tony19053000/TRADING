#!/usr/bin/env python3
"""
EDGEKEEPER: Autonomous AI Options Trading + Execution Intelligence System
Hackathon Live Demonstration Script
"""
import sys
import os
import asyncio
import logging

# Ensure root directory is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("edgekeeper-demo")


async def main():
    logger.info("=================================================================")
    logger.info("  EDGEKEEPER: Autonomous AI Options Trading + Execution Intelligence  ")
    logger.info("  Alpaca AI Trading Agents Hackathon Demo                              ")
    logger.info("=================================================================")

    from app.core.security import validate_paper_trading_safety
    from app.agents.orchestrator import orchestrator_agent

    validate_paper_trading_safety()

    logger.info("\n[1/4] Launching Autopilot State Machine Graph...")
    final_state = await orchestrator_agent.start_autopilot(watchlist=["NVDA", "AAPL"], max_risk=500.0)

    logger.info("\n[2/4] Cycle Complete! Workflow Final Status: %s", final_state.get("status"))
    logger.info("  Active Symbol: %s", final_state.get("active_ticker"))

    if final_state.get("digital_twin_result"):
        twin = final_state["digital_twin_result"]
        logger.info("\n[3/4] Digital Twin Counterfactual Benchmark:")
        logger.info("  - EdgeKeeper Fill Price: $%0.2f", twin.get("edgekeeper_fill_price", 0))
        logger.info("  - Naive Baseline Fill Price: $%0.2f", twin.get("naive_baseline_fill_price", 0))
        logger.info("  - Edge Preserved ($): $%0.2f", twin.get("edge_preserved_dollars", 0))
        logger.info("  - Execution Alpha (bps): %0.0f bps", twin.get("execution_alpha_bps", 0))

    logger.info("\n[4/4] Multi-Agent Event Log History:")
    for log in final_state.get("logs", [])[-5:]:
        logger.info("  [%s] %s: %s", log.get("timestamp", "")[11:19], log.get("agent_name"), log.get("message"))

    logger.info("\n=================================================================")
    logger.info("  DEMO COMPLETED SUCCESSFULLY! READY FOR HACKATHON SUBMISSION.  ")
    logger.info("=================================================================")


if __name__ == "__main__":
    asyncio.run(main())
