# EDGEKEEPER — Persistent AI Agent Context

> **This file is automatically loaded at the start of every Antigravity session.**
> It serves as persistent project memory so the AI assistant never needs to re-explore.
> Last updated: 2026-09-02

---

## 1. Project Identity

- **Name**: EDGEKEEPER — Autonomous AI Options Trading + Execution Intelligence System
- **Purpose**: Built for the **Alpaca AI Trading Agents Hackathon**
- **Status**: ✅ 100% COMPLETE (All 23 phases built, tested, approved)
- **Repo**: `https://github.com/tony19053000/TRADING.git`
- **Developer**: Aayush
- **Core Philosophy**: *"Agents think, quant code calculates, risk code enforces, Alpaca executes."*

---

## 2. Tech Stack

| Layer | Technology |
|---|---|
| **Backend** | Python 3.12+, FastAPI, Pydantic v2, SQLModel, Uvicorn |
| **Agent Orchestration** | LangGraph State Machine Graph + SSE event streaming |
| **LLM** | Google Gemini (`gemini-3.6-flash` primary, `gemini-3.5-flash-lite` fallback) |
| **Quant Engine** | NumPy, SciPy (Black-Scholes analytical pricing & exact Greeks) |
| **Frontend** | React 19, Vite 8, TypeScript 7, Glassmorphic CSS Design System |
| **Database** | SQLite (`edgekeeper.db`) via SQLModel |
| **Broker** | Alpaca Paper Trading API (`https://paper-api.alpaca.markets`) |
| **Python Env** | `.venv` (local virtualenv), dependencies in `requirements.txt` |

---

## 3. Three-Fold Alpaca Integration (Critical Architecture)

1. **Alpaca Trading API (Core Backbone)**: `app/services/alpaca_adapter.py`
   - `AlpacaBrokerAdapter` & `AlpacaMarketDataAdapter`
   - Ground truth for positions, orders, account equity/buying power, market data, fills P&L
2. **Alpaca MCP Server (Agent Tool Layer)**: `app/services/alpaca_mcp_service.py`
   - `@alpaca-open-api/mcp` tool server exposing structured tools to AI agents
   - All tool calls wrapped by EdgeKeeper deterministic risk controls (`validate_trade_risk_limits`)
3. **Alpaca CLI (Developer Tool)**: `scripts/alpaca_cli.py` & `./scripts/alpaca`
   - Commands: `status`, `account`, `positions`, `orders`, `market`, `mcp-check`
   - Used for health checks, smoke testing, and developer verification

---

## 4. Safety Rules (NEVER VIOLATE)

1. **PAPER TRADING LOCK**: `PAPER_TRADING_ONLY=true` is hard-enforced. `APCA_API_BASE_URL` MUST contain `paper-api.alpaca.markets`. Non-paper URL → `RuntimeError`, system fails closed. Enforced in `app/core/security.py`.
2. **DETERMINISTIC RISK GATE**: LLMs/MCP tools CANNOT bypass risk controls. All trades MUST pass `validate_trade_risk_limits` before order submission.
3. **MATH OVER PROMPTING**: LLMs reason; Python/SciPy calculates Black-Scholes pricing, Greeks, spread payoffs, Monte Carlo paths, and position sizing. Sizing formula: `N = min(floor(user_max_risk / max_loss), floor(buying_power / max_loss))`.
4. **SIMULATION ISOLATION**: Futures Engine simulations are strictly separated from real Alpaca paper fills and P&L.

---

## 5. Agent Pipeline (8 Primary Agents, 16 Sub-Agents)

```
Scouts (2A/2B/2C) → Council (3A/3B/3C) → Strategist (4A/4B/4C) → Portfolio Risk (5A/5B)
  → Execution Arena (6A/6B/6C/6D) → Alpaca Order Execution → Guardian (7A/7B/7C)
  → Digital Twin + Evaluator
```

| # | Agent | Sub-Agents | Code Directory | What It Does |
|---|---|---|---|---|
| 1 | **Orchestrator** | — | `app/agents/orchestrator.py` | Manages E2E multi-agent cycle, singleton `orchestrator_agent` |
| 2 | **Market Intelligence** | Price Action (2A), News Sentiment (2B), Market Regime (2C) | `app/agents/market_intelligence/` | Scans watchlist → produces `OpportunityCandidate` objects |
| 3 | **Opportunity Council** | Bull Advocate (3A), Bear Critic (3B), Judge (3C) | `app/agents/council/` | Adversarial debate → APPROVE/WAIT/REJECT decision |
| 4 | **Options Strategist** | Contract Scout (4A), Strategy Builder (4B), Risk Reviewer (4C) | `app/agents/strategist/` | Filters options chains → builds Bull Call / Bear Put vertical spreads |
| 5 | **Portfolio Risk** | Capital Allocator (5A), Exposure Agent (5B) | `app/agents/portfolio/` | Position sizing, concentration limits, risk ceiling enforcement |
| 6 | **Execution Arena** | Aggressive (6A), Patient (6B), Adaptive (6C), Alternative (6D) | `app/agents/arena/` | 1,000 Monte Carlo sims → 4 specialists compete → Arena Judge picks winner |
| 7 | **Guardian** | Order (7A), Thesis (7B), Position (7C) | `app/agents/guardian/` | Monitors fills, reprices limit orders, cancels stale orders |
| 8 | **Evaluator** | — | `app/agents/evaluator/` | Post-trade analysis, writes lessons to SQLite learning memory |

---

## 6. Backend File Map (`app/`)

```
app/
├── __init__.py
├── config.py                          # Settings (pydantic-settings, .env loaded)
├── main.py                            # FastAPI app entry, CORS, lifespan, 14 routers
├── agents/
│   ├── graph.py                       # EdgeKeeperState TypedDict, GraphWorkflow singleton
│   ├── orchestrator.py                # OrchestratorAgent — E2E multi-agent cycle
│   ├── market_intelligence/           # Scout 2A/2B/2C + coordinator
│   ├── council/                       # Bull 3A, Critic 3B, Judge 3C + coordinator
│   ├── strategist/                    # Scout 4A, Builder 4B, Reviewer 4C + coordinator
│   ├── portfolio/                     # Allocator 5A, Exposure 5B + coordinator
│   ├── arena/                         # Execution policies 6A-6D + arena coordinator
│   ├── guardian/                      # Order 7A, Thesis 7B, Position 7C + coordinator
│   └── evaluator/                     # Post-trade evaluator + coordinator
├── api/                               # 14 FastAPI route modules
│   ├── system.py                      # /api/system/* (health, config)
│   ├── events.py                      # /api/events/stream (SSE)
│   ├── workflow.py                    # /api/workflow/* (start, stop, status)
│   ├── scanner.py                     # /api/scanner/*
│   ├── council.py                     # /api/council/*
│   ├── strategist.py                  # /api/strategist/*
│   ├── portfolio.py                   # /api/portfolio/*
│   ├── futures.py                     # /api/futures/*
│   ├── arena.py                       # /api/arena/*
│   ├── order.py                       # /api/order/*
│   ├── guardian.py                    # /api/guardian/*
│   ├── twin.py                        # /api/twin/*
│   ├── evaluator.py                   # /api/evaluator/*
│   └── audit.py                       # /api/audit/*
├── core/
│   ├── database.py                    # SQLModel engine + init_db()
│   ├── events.py                      # EventBus singleton (in-memory SSE pub/sub)
│   └── security.py                    # Paper trading safety lock
├── futures/
│   ├── scenario_generator.py          # 1,000 path Monte Carlo (bootstrap + GBM + stress)
│   ├── option_repricer.py             # Reprices options across simulated paths
│   └── evaluator.py                   # Futures scenario evaluator
├── models/
│   ├── domain.py                      # Pydantic domain models (OptionContract, OptionSpread, etc.)
│   ├── agent_schemas.py               # Gemini structured output schemas
│   └── database_models.py            # SQLModel DB models (AuditLog, TradeMemory)
├── quant/
│   ├── options_math.py                # Black-Scholes pricing + Greeks + spread payoff
│   ├── risk_engine.py                 # Deterministic risk sizing + validation
│   └── indicators.py                  # Technical indicators (RSI, SMA, Bollinger)
├── services/
│   ├── alpaca_adapter.py              # AlpacaBrokerAdapter + AlpacaMarketDataAdapter
│   ├── alpaca_mcp_service.py          # AlpacaMCPService (MCP tool layer)
│   ├── gemini_client.py               # GeminiClient (LLM with rate-limit backoff + fallback)
│   ├── order_execution_service.py     # Multi-leg paper order submission
│   └── audit_service.py              # AuditService (SQLite audit log)
└── twin/
    ├── counterfactual_engine.py        # Digital Twin replay engine
    └── naive_baseline.py              # Naive Market Order baseline for comparison
```

---

## 7. Frontend File Map (`frontend/`)

```
frontend/
├── index.html
├── package.json                       # React 19, Vite 8, TypeScript 7
├── vite.config.ts                     # Proxy /api → localhost:8000
├── src/
│   ├── main.tsx                       # React root
│   ├── App.tsx                        # Main layout, SSE polling, autopilot controls
│   ├── App.css                        # Glassmorphic dark-mode design system
│   ├── index.css                      # Base CSS variables + reset
│   └── components/
│       ├── Header.tsx                 # Status bar (connection, active ticker)
│       ├── AutopilotCard.tsx          # Start/Stop, watchlist input, max risk
│       ├── PipelineStepsCard.tsx       # 8-step visual progress tracker
│       ├── MarketIntelligenceCard.tsx  # Scout scan results display
│       ├── CouncilDebateCard.tsx       # Bull vs Bear debate view
│       ├── OptionsStrategyCard.tsx     # Spread details + risk audit
│       ├── ArenaHeatmapCard.tsx        # Arena simulation heatmap
│       ├── GuardianEvaluatorCard.tsx   # Order/Guardian status
│       ├── DigitalTwinCard.tsx         # Counterfactual comparison
│       └── LiveLogsCard.tsx           # Real-time SSE log stream
```

---

## 8. Key Domain Models (from `app/models/domain.py`)

- `SignalDirection`: BULLISH / BEARISH / NEUTRAL
- `CouncilDecisionType`: APPROVE / WAIT / REJECT
- `StrategyType`: BULL_CALL_SPREAD / BEAR_PUT_SPREAD
- `ExecutionSpecialistType`: AGGRESSIVE / PATIENT / ADAPTIVE / ALTERNATIVE_CONTRACT
- `GuardianActionType`: WAIT / REPRICE / CANCEL / HOLD / REDUCE / TAKE_PROFIT / CUT_LOSS / EXIT
- `OptionContract`: Full options contract model (strike, bid/ask/mid, Greeks, IV)
- `OptionSpread`: Vertical spread model (long/short legs, payoffs, break-even)
- `OpportunityCandidate`: Scout output with confidence & evidence
- `OpportunityDebate`: Council debate result
- `ExecutionProposal`: Arena specialist proposal
- `SimulationSummary`: 1,000-path Monte Carlo result
- `DigitalTwinComparison`: Counterfactual benchmark result

---

## 9. LangGraph State (`EdgeKeeperState` in `app/agents/graph.py`)

Singleton `workflow` manages state with fields: `workflow_id`, `status`, `trading_config`, `active_ticker`, `market_data`, `opportunity_candidate`, `council_debate`, `council_decision`, `options_strategy`, `risk_approval`, `execution_proposals`, `simulation_results`, `selected_execution_plan`, `alpaca_order`, `guardian_status`, `digital_twin_result`, `logs`.

Status transitions: `IDLE → SCANNING → DEBATING → STRATEGIZING → SIMULATING → EXECUTING → GUARDIAN → COMPLETED` (or `REJECTED`/`CANCELLED`).

---

## 10. Environment Variables (`.env`)

```
ENVIRONMENT=development
PAPER_TRADING_ONLY=true
APCA_API_BASE_URL=https://paper-api.alpaca.markets
ALPACA_API_KEY=<paper key>
ALPACA_SECRET_KEY=<paper secret>
GEMINI_API_KEY=<gemini key>
GEMINI_PRIMARY_MODEL=gemini-3.6-flash
GEMINI_FALLBACK_MODEL=gemini-3.5-flash-lite
DATABASE_URL=sqlite:///./edgekeeper.db
DEFAULT_USER_MAX_RISK=500.00
DEFAULT_WATCHLIST=SPY,QQQ,AAPL,MSFT,NVDA,TSLA
```

---

## 11. How to Run

```bash
# Backend API (port 8000)
./.venv/bin/uvicorn app.main:app --reload --port 8000

# Frontend Dashboard (port 5173)
cd frontend && npm run dev

# Tests (79 passing)
./.venv/bin/pytest -v

# CLI Tools
./scripts/alpaca status
./scripts/alpaca mcp-check

# Hackathon Demo
./.venv/bin/python scripts/run_demo.py
```

---

## 12. Testing

- **17 unit test files** in `tests/unit/` — covers quant math, every agent stage, safety, financial validation, observability
- **4 integration test files** in `tests/integration/` — Alpaca adapter, paper order execution, multi-agent orchestration, E2E demo flow
- **79 / 79 tests passing 100%**

---

## 13. Architectural Decisions (ADRs)

- **ADR-001**: Three-Fold Alpaca Integration Architecture (Trading API + MCP Server + CLI)
- **ADR-002**: Math Over Prompting — LLMs reason, Python/SciPy calculates

---

## 14. Futures Simulation Model

The Futures Engine generates 1,000 price paths **locally** (no API calls):
- **Historical Block Bootstrap (10%)**: Resamples historical log returns
- **Regime-Conditioned Monte Carlo (80%)**: GBM conditioned on Market Regime Scout state
- **Stress Scenarios (10%)**: Jump-diffusion shock paths (±5–15% gaps)

Simulation results are used ONLY by the Execution Arena Judge. Ground truth comes from Alpaca API fills.

---

## 15. Trading Model

Defined-risk vertical spreads only:
- **Bull Call Spread**: Buy Call K₁, Sell Call K₂. Max Loss = Net Debit × 100. Max Profit = (K₂ − K₁ − Net Debit) × 100.
- **Bear Put Spread**: Buy Put K₂, Sell Put K₁. Max Loss = Net Debit × 100. Max Profit = (K₂ − K₁ − Net Debit) × 100.

---

## 16. Conventions & Patterns

- **Singletons**: `settings` (config), `workflow` (graph state), `event_bus` (SSE), `orchestrator_agent`, service instances
- **Pydantic v2**: All domain models, config via `pydantic-settings`
- **Async**: All agent coordinators and orchestrator are async
- **SSE Event Bus**: `app/core/events.py` — agents publish events, frontend subscribes via `/api/events/stream`
- **Frontend polling**: App.tsx polls `/api/workflow/status` every 1.5s
- **Fallback URLs**: Frontend tries relative `/api/*` first, falls back to `http://localhost:8000/api/*`
- **Gemini client**: Rate-limit backoff, primary/fallback model switching, deterministic Pydantic schema fallbacks
- **Alpaca account**: Paper account ID `PA30Z6IQP4VX`, ~$100k equity, ~$400k buying power

---

## 17. Adversarial Agent Auditor & Stress-Testing Subagent

- **Skill**: `.agents/skills/adversarial-agent-auditor/SKILL.md`
- **Harness**: `scripts/audit_agent.py` (`./.venv/bin/python scripts/audit_agent.py <agent_name>`)
- **Role**: Unbiased, skeptical, strict testing subagent. Evaluates any specified AI agent or sub-agent under extreme real-world market stress, adversarial corner cases, flash crashes, inverted options, illiquid chains, sub-contract risk budgets, and deterministic math consistency. Zero sugarcoating.

