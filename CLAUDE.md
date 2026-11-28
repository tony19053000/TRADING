# CLAUDE.md — Claude Code Developer & Agent Guide

> **Welcome Claude Code!** This file is the primary onboarding guide for running, building, testing, and modifying **EDGEKEEPER**.
> Last updated: 2026-09-02

---

## 🛡️ Project Summary

- **Project Name**: **EDGEKEEPER** — Autonomous AI Options Trading + Execution Intelligence System
- **Hackathon**: Built for the **Alpaca AI Trading Agents Hackathon**
- **Repository**: `https://github.com/tony19053000/TRADING.git`
- **Core Philosophy**: *"Agents think, quant code calculates, risk code enforces, Alpaca executes."*
- **Status**: ✅ **100% COMPLETE** (23/23 phases built, 79/79 unit & integration tests passing).

---

## ⚡ Fast-Start Commands for Claude Code

Always use the local `.venv` environment for Python executions:

### 1. Test Suite Execution
```bash
# Run full test suite (79 tests)
./.venv/bin/pytest -v

# Run unit tests only
./.venv/bin/pytest tests/unit/ -v

# Run integration tests only
./.venv/bin/pytest tests/integration/ -v

# Run a specific test file
./.venv/bin/pytest tests/unit/test_quant.py -v
```

### 2. Launching Services
```bash
# Backend FastAPI Server (Port 8000)
./.venv/bin/uvicorn app.main:app --reload --port 8000

# Frontend Dashboard (Port 5173)
cd frontend && npm run dev

# Frontend Build & Verification
cd frontend && npm run build
```

### 3. Developer CLI & Operational Tools
```bash
# Alpaca CLI Health & Account Status
./scripts/alpaca status
./scripts/alpaca account
./scripts/alpaca positions
./scripts/alpaca orders
./scripts/alpaca mcp-check

# Run Adversarial Agent Auditor (Stress-test agents)
./.venv/bin/python scripts/audit_agent.py all
./.venv/bin/python scripts/audit_agent.py orchestrator

# Run E2E Hackathon Demo Flow
./.venv/bin/python scripts/run_demo.py
```

---

## 🏗️ Tech Stack

| Layer | Technology |
|---|---|
| **Language** | Python 3.12+, TypeScript 5+ |
| **Backend Framework** | FastAPI, Pydantic v2, SQLModel, Uvicorn |
| **Agent Orchestration** | LangGraph State Machine Graph (`EdgeKeeperState`) + real-time SSE event streaming |
| **LLM Provider** | Google Gemini (`gemini-3.6-flash` primary, `gemini-3.5-flash-lite` fallback) |
| **Quant Engine** | NumPy, SciPy (Black-Scholes analytical pricing & exact Greeks) |
| **Futures Engine** | 1,000 local Monte Carlo scenarios (Bootstrap + Regime-conditioned GBM + Jump diffusion) |
| **Frontend** | React 19, Vite 8, TypeScript 7, Glassmorphic Dark Design System |
| **Database** | SQLite (`edgekeeper.db`) via SQLModel |
| **Broker Integration** | Alpaca Paper Trading API (`https://paper-api.alpaca.markets`) |

---

## 🔒 Mandatory Safety Rules & Non-Negotiable Constraints

1. **PAPER TRADING LOCK**: `PAPER_TRADING_ONLY=true` is hard-enforced in `app/core/security.py`. `APCA_API_BASE_URL` MUST contain `paper-api.alpaca.markets`. Any non-paper URL triggers a `RuntimeError` and fails closed immediately. Never alter or bypass this security check.
2. **DETERMINISTIC RISK GATE**: LLMs and agent tool calls CANNOT bypass risk limits. All trades MUST pass `validate_trade_risk_limits` before order submission.
3. **MATH OVER PROMPTING**: LLMs reason; Python/SciPy code strictly calculates Black-Scholes pricing, Greeks, spread payoffs, and position sizing.
   - Sizing formula: $N = \min(\lfloor \frac{\text{user\_max\_risk}}{\text{max\_loss}} \rfloor, \lfloor \frac{\text{buying\_power}}{\text{max\_loss}} \rfloor)$.
4. **SIMULATION ISOLATION**: Futures Engine (1,000 Monte Carlo paths) simulations are strictly local and used for Arena selection; ground truth comes strictly from Alpaca API paper fills.

---

## 🏛️ Three-Fold Alpaca Architecture

1. **Alpaca Trading API (Core Backbone)**: `app/services/alpaca_adapter.py`
   - `AlpacaBrokerAdapter` & `AlpacaMarketDataAdapter`
   - Ground truth for positions, orders, account equity, buying power, market data, and fills P&L.
2. **Alpaca MCP Server (Agent Tool Layer)**: `app/services/alpaca_mcp_service.py`
   - `@alpaca-open-api/mcp` tool server exposing structured tools to AI agents.
   - Wrapped by EdgeKeeper deterministic risk controls (`validate_trade_risk_limits`).
3. **Alpaca CLI (Developer Tool)**: `scripts/alpaca_cli.py` & `./scripts/alpaca`
   - Commands: `status`, `account`, `positions`, `orders`, `market`, `mcp-check`.

---

## 🤖 Multi-Agent Pipeline (8 Primary Stages, 16 Specialist Sub-Agents)

```
Scouts (2A/2B/2C) ➔ Council (3A/3B/3C) ➔ Strategist (4A/4B/4C) ➔ Portfolio Risk (5A/5B)
  ➔ Execution Arena (6A/6B/6C/6D) ➔ Alpaca Order Execution ➔ Guardian (7A/7B/7C)
  ➔ Digital Twin + Evaluator
```

| # | Agent | Sub-Agents | Location | Role |
|---|---|---|---|---|
| 1 | **Orchestrator** | — | `app/agents/orchestrator.py` | Manages E2E multi-agent cycle over LangGraph |
| 2 | **Market Intelligence** | Price Action (2A), News Sentiment (2B), Market Regime (2C) | `app/agents/market_intelligence/` | Scans watchlist ➔ `OpportunityCandidate` |
| 3 | **Opportunity Council** | Bull Advocate (3A), Bear Critic (3B), Judge (3C) | `app/agents/council/` | Adversarial debate ➔ APPROVE / WAIT / REJECT |
| 4 | **Options Strategist** | Contract Scout (4A), Strategy Builder (4B), Risk Reviewer (4C) | `app/agents/strategist/` | Filters chain ➔ Bull Call / Bear Put spread |
| 5 | **Portfolio Risk** | Capital Allocator (5A), Exposure Agent (5B) | `app/agents/portfolio/` | Position sizing & risk ceiling validation |
| 6 | **Execution Arena** | Aggressive (6A), Patient (6B), Adaptive (6C), Alternative (6D) | `app/agents/arena/` | 1,000 Monte Carlo sims ➔ Arena Judge selects policy |
| 7 | **Guardian** | Order (7A), Thesis (7B), Position (7C) | `app/agents/guardian/` | Fills monitoring, limit repricing, exit execution |
| 8 | **Evaluator** | — | `app/agents/evaluator/` | Post-trade counterfactual Digital Twin & SQLite memory |

---

## 📁 Repository Structure & Key File Map

```
TRADING/
├── app/
│   ├── config.py                      # Pydantic-settings config (.env loader)
│   ├── main.py                        # FastAPI entry point, CORS, 14 route modules
│   ├── agents/
│   │   ├── graph.py                   # LangGraph EdgeKeeperState & Workflow singleton
│   │   ├── orchestrator.py            # OrchestratorAgent — main lifecycle coordinator
│   │   ├── market_intelligence/       # Scout 2A/2B/2C + coordinator
│   │   ├── council/                   # Bull 3A, Critic 3B, Judge 3C + coordinator
│   │   ├── strategist/                # Scout 4A, Builder 4B, Reviewer 4C + coordinator
│   │   ├── portfolio/                 # Allocator 5A, Exposure 5B + coordinator
│   │   ├── arena/                     # Execution policies 6A-6D + arena coordinator
│   │   ├── guardian/                  # Watchdog 7A, 7B, 7C + coordinator
│   │   └── evaluator/                 # Post-trade evaluator + memory
│   ├── api/                           # 14 REST API endpoints (system, workflow, events, etc.)
│   ├── core/
│   │   ├── database.py                # SQLModel SQLite engine setup
│   │   ├── events.py                  # EventBus singleton (in-memory SSE pub/sub)
│   │   └── security.py                # Paper trading safety lock
│   ├── futures/                       # Monte Carlo 1,000-path scenario generator & repricer
│   ├── models/                        # Domain models, Agent schemas, DB models
│   ├── quant/                         # Black-Scholes math, Greeks, Risk sizing
│   ├── services/                      # Alpaca adapter, MCP service, Gemini client
│   └── twin/                          # Digital Twin counterfactual engine
├── frontend/                          # React 19 + Vite 8 Glassmorphic UI Dashboard
│   ├── src/App.tsx                    # Main layout, SSE polling, Autopilot control
│   └── src/components/                # Pipeline cards for each agent stage
├── scripts/
│   ├── alpaca                         # Alpaca CLI executable wrapper
│   ├── alpaca_cli.py                  # Developer Alpaca CLI
│   ├── audit_agent.py                 # Adversarial Agent Auditor harness
│   └── run_demo.py                    # Hackathon demo runner
└── tests/                             # 79 total unit & integration tests
```

---

## 💡 Code Conventions & Architectural Patterns

- **Python Virtualenv**: Always invoke Python binaries via `./.venv/bin/python` or `./.venv/bin/pytest`.
- **Async Pattern**: All agent coordinators (`MarketIntelligenceCoordinator`, `CouncilCoordinator`, etc.) and service calls are `async`.
- **Singletons**:
  - `settings` (`app/config.py`)
  - `workflow` (`app/agents/graph.py`)
  - `event_bus` (`app/core/events.py`)
  - `orchestrator_agent` (`app/agents/orchestrator.py`)
- **Pydantic v2 Schemas**: All domain objects use Pydantic v2 (`app/models/domain.py`). Gemini structured responses use JSON schema definitions in `app/models/agent_schemas.py`.
- **Real-Time Communication**: Agent state updates publish events via `event_bus.publish()`. The frontend consumes them over Server-Sent Events (SSE) at `/api/events/stream` and polls `/api/workflow/status`.
- **LLM Rate-Limiting & Fallback**: `GeminiClient` (`app/services/gemini_client.py`) includes exponential backoff retry and automatically falls back from `gemini-3.6-flash` to `gemini-3.5-flash-lite` on quota errors.

---

## 🧪 Testing Guidelines for Claude Code

When implementing changes or debugging:
1. Run `./.venv/bin/pytest -v` to ensure zero regression across all 79 tests.
2. If modifying quant logic or risk sizing, check `tests/unit/test_quant.py` and `tests/unit/test_risk_engine.py`.
3. If modifying agents or state workflow, check `tests/unit/test_orchestrator.py` and `tests/integration/test_multi_agent_orchestration.py`.
4. Run `./scripts/alpaca mcp-check` to verify Alpaca connectivity.
5. Use `scripts/audit_agent.py` to run stress tests on modified agents.
