# EDGEKEEPER 🛡️📈
### Autonomous AI Options Trading + Execution Intelligence System
**Built for the Alpaca AI Trading Agents Hackathon**

---

## 🌟 Executive Summary

**EDGEKEEPER** is a production-grade multi-agent autonomous options trading platform designed to eliminate multi-leg execution drag, slippage, and emotion in volatile markets.

EdgeKeeper orchestrates **8 Primary Agents and 16 Specialist Sub-Agents** over a **LangGraph State Machine Graph**, running **1,000 hybrid futures price path simulations** to pit 4 competing execution specialists in a real-time **Execution Arena** before placing a single paper order.

---

## 🏛️ Three-Fold Alpaca Integration Architecture

EdgeKeeper integrates all three core Alpaca technologies:

1. **Alpaca Trading API (Core Backbone)**:
   - Centralized `AlpacaBrokerAdapter` & `AlpacaMarketDataAdapter` (`app/services/alpaca_adapter.py`).
   - Programmatic source of ground truth for real paper positions, buying power, market data, and actual fills P&L.
2. **Alpaca Trading MCP Server (Agent Tool Layer)**:
   - Configured in `AlpacaMCPService` (`app/services/alpaca_mcp_service.py`) running `@alpaca-open-api/mcp`.
   - Exposes structured Alpaca tools to AI agents, wrapped by EdgeKeeper deterministic risk controls (`validate_trade_risk_limits`).
3. **Alpaca CLI (Operational & Developer Verification Tool)**:
   - Built as `./scripts/alpaca` (`scripts/alpaca_cli.py`).
   - Developer CLI supporting commands (`status`, `account`, `positions`, `orders`, `market`, `mcp-check`) for developer health checks, paper account verification, and smoke testing.

---

## ⚡ The EdgeKeeper Guarantee: Math Over Prompting

> **"AGENTS THINK, QUANT CODE CALCULATES, RISK CODE ENFORCES, ALPACA EXECUTES."**

- **Black-Scholes Analytical Pricing & Greeks**: Exact analytical pricing, Delta, Gamma, Theta, Vega, Rho.
- **Deterministic Risk Sizing**: Sizing formula $N_{\text{contracts}} = \min(\lfloor \frac{\text{user\_max\_risk}}{\text{max\_loss}} \rfloor, \lfloor \frac{\text{buying\_power}}{\text{max\_loss}} \rfloor)$ strictly overrides LLM outputs.
- **Paper Trading Safety Lock**: EdgeKeeper unconditionally asserts `APCA_API_BASE_URL` contains `paper-api.alpaca.markets` and aborts immediately if non-paper endpoints are detected.

---

## 🚀 Quickstart Guide

### 1. Developer CLI Status Audit
```bash
./scripts/alpaca status
./scripts/alpaca mcp-check
```

### 2. Run Test Suite (79 Tests Passing)
```bash
./.venv/bin/pytest -v
```

### 3. Launch Hackathon CLI Demo
```bash
./.venv/bin/python scripts/run_demo.py
```

### 4. Launch Web Command Center
```bash
# Terminal 1: Backend FastAPI
./.venv/bin/uvicorn app.main:app --reload --port 8000

# Terminal 2: Frontend Dashboard
cd frontend && npm run dev
```
Open [http://localhost:5173](http://localhost:5173) in your browser.
