# EDGEKEEPER 🛡️📈
### Autonomous AI Options Trading + Execution Intelligence System
**Built for the Alpaca AI Trading Agents Hackathon**

---

## 🤖 Claude Code & AI Agent Handover Quickstart

If you are using **Claude Code** or another AI agent to inspect, test, or develop in this repository:

- 📖 **Claude Code Instruction Guide**: [`CLAUDE.md`](file:///home/aayush/Desktop/TRADING/CLAUDE.md) *(Automatically loaded by Claude Code)*
- 🧠 **Persistent Context & Architecture**: [`AGENTS.md`](file:///home/aayush/Desktop/TRADING/AGENTS.md) & [`CONTEXT.md`](file:///home/aayush/Desktop/TRADING/CONTEXT.md)
- 📊 **Project Status & Phase Dashboard**: [`STATUS.md`](file:///home/aayush/Desktop/TRADING/STATUS.md) *(100% Complete, 23/23 Phases)*
- 🧪 **Full Test Suite**: `./.venv/bin/pytest -v` *(79/79 tests passing)*
- 🛠️ **Developer CLI**: `./scripts/alpaca status` & `./scripts/alpaca mcp-check`

---

## 🌟 Executive Summary

**EDGEKEEPER** is a production-grade multi-agent autonomous options trading platform designed to eliminate multi-leg execution drag, slippage, and emotion in volatile markets.

EdgeKeeper orchestrates **8 Primary Agents and 16 Specialist Sub-Agents** over a **LangGraph State Machine Graph**, running **1,000 hybrid futures price path simulations** to pit 4 competing execution specialists in a real-time **Execution Arena** before placing a single paper order.

---

## 🏛️ Three-Fold Alpaca Integration Architecture

EdgeKeeper integrates all three core Alpaca technologies:

1. **Alpaca Trading API (Core Backbone)**:
   - Centralized `AlpacaBrokerAdapter` & `AlpacaMarketDataAdapter` ([`app/services/alpaca_adapter.py`](file:///home/aayush/Desktop/TRADING/app/services/alpaca_adapter.py)).
   - Programmatic source of ground truth for real paper positions, buying power, market data, and actual fills P&L.
2. **Alpaca Trading MCP Server (Agent Tool Layer)**:
   - Configured in `AlpacaMCPService` ([`app/services/alpaca_mcp_service.py`](file:///home/aayush/Desktop/TRADING/app/services/alpaca_mcp_service.py)) running `@alpaca-open-api/mcp`.
   - Exposes structured Alpaca tools to AI agents, wrapped by EdgeKeeper deterministic risk controls (`validate_trade_risk_limits`).
3. **Alpaca CLI (Operational & Developer Verification Tool)**:
   - Built as `./scripts/alpaca` ([`scripts/alpaca_cli.py`](file:///home/aayush/Desktop/TRADING/scripts/alpaca_cli.py)).
   - Developer CLI supporting commands (`status`, `account`, `positions`, `orders`, `market`, `mcp-check`) for developer health checks, paper account verification, and smoke testing.

---

## ⚡ The EdgeKeeper Guarantee: Math Over Prompting

> **"AGENTS THINK, QUANT CODE CALCULATES, RISK CODE ENFORCES, ALPACA EXECUTES."**

- **Black-Scholes Analytical Pricing & Greeks**: Exact analytical pricing, Delta, Gamma, Theta, Vega, Rho.
- **Deterministic Risk Sizing**: Sizing formula $N_{\text{contracts}} = \min(\lfloor \frac{\text{user\_max\_risk}}{\text{max\_loss}} \rfloor, \lfloor \frac{\text{buying\_power}}{\text{max\_loss}} \rfloor)$ strictly overrides LLM outputs.
- **Paper Trading Safety Lock**: EdgeKeeper unconditionally asserts `APCA_API_BASE_URL` contains `paper-api.alpaca.markets` and aborts immediately if non-paper endpoints are detected (`app/core/security.py`).

---

## 🤖 Multi-Agent Pipeline (24 Total Agents)

```
Scouts (2A/2B/2C) ➔ Council (3A/3B/3C) ➔ Strategist (4A/4B/4C) ➔ Portfolio Risk (5A/5B)
  ➔ Execution Arena (6A/6B/6C/6D) ➔ Alpaca Order Execution ➔ Guardian (7A/7B/7C)
  ➔ Digital Twin + Evaluator
```

1. **Orchestrator Agent**: Controls cycle over `LangGraph` (`app/agents/orchestrator.py`).
2. **Market Intelligence**: Price Action, News Sentiment, Market Regime Scouts (`app/agents/market_intelligence/`).
3. **Opportunity Council**: Bull Advocate vs. Bear Critic ➔ Council Judge (`app/agents/council/`).
4. **Options Strategist**: Scout, Strategy Builder, Risk Reviewer (`app/agents/strategist/`).
5. **Portfolio Risk Agent**: Sizing & exposure enforcement (`app/agents/portfolio/`).
6. **Execution Arena**: 1,000 Monte Carlo paths ➔ Aggressive/Patient/Adaptive/Alternative policy evaluation (`app/agents/arena/`).
7. **Guardian Agent**: Live order monitoring, limit repricing, exit triggers (`app/agents/guardian/`).
8. **Evaluator Agent**: Post-trade analysis, counterfactual Digital Twin, SQLite memory (`app/agents/evaluator/`).

---

## 🚀 Quickstart Guide

### 1. Run Test Suite (79 Tests Passing)
```bash
./.venv/bin/pytest -v
```

### 2. Developer CLI Status Audit
```bash
./scripts/alpaca status
./scripts/alpaca mcp-check
```

### 3. Stress-Test Agents (Adversarial Agent Auditor)
```bash
./.venv/bin/python scripts/audit_agent.py all
```

### 4. Launch Hackathon CLI Demo
```bash
./.venv/bin/python scripts/run_demo.py
```

### 5. Launch Web Command Center
```bash
# Terminal 1: Backend FastAPI
./.venv/bin/uvicorn app.main:app --reload --port 8000

# Terminal 2: Frontend Dashboard
cd frontend && npm run dev
```
Open [http://localhost:5173](http://localhost:5173) in your browser.
