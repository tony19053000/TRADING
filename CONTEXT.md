# EDGEKEEPER — Persistent Master Context & Architecture

> **This file is the authoritative source of truth for EdgeKeeper.**
> Any new session or assistant must read this file to understand the system completely.
> Last updated: 2026-09-02

---

## 1. Executive Summary & Product Identity

- **Project Name**: **EDGEKEEPER** — Autonomous AI Options Trading + Execution Intelligence System
- **Hackathon**: **Alpaca AI Trading Agents Hackathon** (lablab.ai × Alpaca)
- **Repo**: `https://github.com/tony19053000/TRADING.git`
- **Core Philosophy**: *"Agents think, quant code calculates, risk code enforces, Alpaca executes."*
- **The Central Problem Solved**: A theoretically good trading idea often becomes a bad trade because of execution friction, wide bid/ask spreads, illiquidity, late entries, or market regime shifts. EdgeKeeper solves the **Signal → Execution → Realized P&L Gap**.

---

## 2. Tech Stack

| Component | Technology |
|---|---|
| **Backend** | Python 3.12+, FastAPI, Pydantic v2, SQLModel, Uvicorn |
| **Agent Orchestration** | LangGraph State Machine Graph with real-time SSE event streaming |
| **LLM Engine** | Google Gemini (`gemini-3.6-flash` primary, `gemini-3.5-flash-lite` fallback) |
| **Quantitative Engine** | NumPy, SciPy (Analytical Black-Scholes pricing, exact Greeks, spread payoffs) |
| **Futures Engine** | 1,000 local Monte Carlo scenarios (Bootstrap + Regime GBM + Jump Diffusion) |
| **Frontend** | React 19, Vite 8, TypeScript 7, Glassmorphic CSS Design System |
| **Database** | SQLite (`edgekeeper.db`) via SQLModel |
| **Broker** | Alpaca Paper Trading API (`https://paper-api.alpaca.markets`) |

---

## 3. Mandatory Architectural Pillars

1. **Three-Fold Alpaca Architecture**:
   - **Alpaca Trading API (Application Backbone)**: `app/services/alpaca_adapter.py` — Ground truth for paper account equity, buying power, real positions, option chains, and order fills.
   - **Alpaca Trading MCP Server (Agent Tool Layer)**: `app/services/alpaca_mcp_service.py` — `@alpaca-open-api/mcp` structured tools wrapped by EdgeKeeper deterministic risk gate.
   - **Alpaca CLI (Operational & Verification Tool)**: `scripts/alpaca_cli.py` & `./scripts/alpaca` — Developer tools for status, accounts, positions, orders, market bars, and MCP checks.

2. **Deterministic Risk Gate & "Math Over Prompting"**:
   - LLMs provide qualitative reasoning; Python/SciPy quant code strictly calculates Black-Scholes pricing, Greeks, spread payoffs, and position sizing.
   - Position sizing formula: $N_{\text{contracts}} = \min(\lfloor \frac{\text{user\_max\_risk}}{\text{max\_loss}} \rfloor, \lfloor \frac{\text{buying\_power}}{\text{max\_loss}} \rfloor)$.
   - All orders MUST pass `validate_trade_risk_limits` before submission to Alpaca.

3. **Paper Trading Safety Lock**:
   - `PAPER_TRADING_ONLY=true` is hard-enforced in `app/core/security.py`.
   - `APCA_API_BASE_URL` MUST contain `paper-api.alpaca.markets`. Non-paper URL triggers `RuntimeError` and fails closed.

4. **Futures Engine vs. Real Paper P&L Isolation**:
   - 1,000 Monte Carlo futures are evaluated locally for Arena selection only. Real P&L is strictly retrieved from Alpaca Paper fills.

---

## 4. Multi-Agent Pipeline (8 Primary Agents, 16 Sub-Agents = 24 Total)

```
[1. Orchestrator (LangGraph)]
         │
         ▼
[2. Market Intelligence] ── (Price Action 2A, News Sentiment 2B, Market Regime 2C)
         │ (OpportunityCandidate)
         ▼
[3. Opportunity Council] ── (Bull Advocate 3A vs. Bear Critic 3B ──> Judge 3C)
         │ (APPROVE / WAIT / REJECT)
         ▼
[4. Options Strategist]  ── (Contract Scout 4A, Strategy Builder 4B, Risk Reviewer 4C)
         │ (Bull Call Spread / Bear Put Spread)
         ▼
[5. Portfolio Risk]      ── (Capital Allocator 5A, Exposure Agent 5B)
         │ (Approved Contract Sizing)
         ▼
[6. Execution Arena]     ── (Aggressive 6A, Patient 6B, Adaptive 6C, Alternative 6D)
         │ 1,000 Monte Carlo Futures Simulation ──> Arena Judge selects winner
         ▼
[Deterministic Risk Gate] ── (validate_trade_risk_limits)
         │
         ▼
[Alpaca Paper Order]     ── (Multi-leg paper order execution via Alpaca Trading API)
         │
         ▼
[7. Guardian Agent]      ── (Order Watchdog 7A, Thesis Watchdog 7B, Position Watchdog 7C)
         │ (WAIT / REPRICE / CANCEL / HOLD / REDUCE / TAKE_PROFIT / CUT_LOSS / EXIT)
         ▼
[8. Digital Twin & Evaluator] ── (Counterfactual benchmark vs. Naive baseline + SQLite memory)
```

---

## 5. Project Directory & File Map

```
TRADING/
├── .env                              # Environment secrets (Alpaca keys, Gemini key)
├── .env.example                      # Template for environment variables
├── AGENTS.md                         # Persistent context loaded by Antigravity
├── ARCHITECTURE.md                   # System architectural topology & diagrams
├── CONTEXT.md                        # Master recovery & session memory (this file)
├── DECISIONS.md                      # Architectural Decision Records (ADRs)
├── DEVELOPMENT_PLAN.md               # All 23 development phases
├── PROJECT_REQUIREMENTS.md           # Product requirements specification
├── README.md                         # Public repository overview & quickstart
├── RULES.md                          # Safety, execution, and boundary rules
├── SIMULATION_MODEL.md               # Futures Engine & Monte Carlo documentation
├── STATUS.md                         # Completion dashboard (100% complete)
├── TRADING_MODEL.md                  # Vertical spread models & execution rules
├── app/
│   ├── config.py                     # Pydantic-settings config (.env loader)
│   ├── main.py                       # FastAPI application & router mounting
│   ├── agents/                       # Multi-agent implementations
│   │   ├── graph.py                  # LangGraph EdgeKeeperState & workflow
│   │   ├── orchestrator.py           # OrchestratorAgent lifecycle manager
│   │   ├── market_intelligence/      # Scouts 2A, 2B, 2C + coordinator
│   │   ├── council/                  # Bull 3A, Critic 3B, Judge 3C + coordinator
│   │   ├── strategist/               # Scout 4A, Builder 4B, Reviewer 4C + coordinator
│   │   ├── portfolio/                # Allocator 5A, Exposure 5B + coordinator
│   │   ├── arena/                    # Execution policies 6A-6D + arena coordinator
│   │   ├── guardian/                 # Watchdogs 7A, 7B, 7C + coordinator
│   │   └── evaluator/                # Evaluator agent + SQLite learning memory
│   ├── api/                          # 14 FastAPI REST route modules
│   ├── core/                         # Database, SSE EventBus, Security locks
│   ├── futures/                      # 1,000-path Monte Carlo & option repricer
│   ├── models/                       # Domain models, Agent schemas, DB models
│   ├── quant/                        # Black-Scholes math, Greeks, Risk sizing
│   ├── services/                     # Alpaca API adapter, MCP service, Gemini client
│   └── twin/                         # Digital Twin counterfactual engine
├── frontend/                         # React 19 + Vite 8 + TypeScript dashboard
├── scripts/
│   ├── alpaca                        # Alpaca CLI executable wrapper
│   ├── alpaca_cli.py                 # Alpaca CLI implementation
│   ├── audit_agent.py                # Adversarial Agent Auditor harness
│   └── run_demo.py                   # E2E demo runner script
└── tests/
    ├── integration/                  # 4 integration test files (11 tests)
    └── unit/                         # 17 unit test files (68 tests)
```

---

## 6. How to Run & Verify

```bash
# Backend API (port 8000)
./.venv/bin/uvicorn app.main:app --reload --port 8000

# Frontend Dashboard (port 5173)
cd frontend && npm run dev

# Full Test Suite (79/79 passing)
./.venv/bin/pytest -v

# Adversarial Agent Auditor (all agents)
./.venv/bin/python scripts/audit_agent.py all

# Alpaca CLI Operations Check
./scripts/alpaca status
./scripts/alpaca mcp-check

# Live Hackathon Demo
./.venv/bin/python scripts/run_demo.py
```
