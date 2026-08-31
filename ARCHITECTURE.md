# EDGEKEEPER: System Architecture & Technical Specification

## 1. High-Level System Architecture

```
                                  ┌──────────────────────────────────────────────────────────┐
                                  │                  EDGEKEEPER FRONTEND                     │
                                  │   React / Next.js / TypeScript / Tailwind CSS / SSE UI   │
                                  └────────────────────────────┬─────────────────────────────┘
                                                               │ HTTP REST / SSE Stream
                                                               ▼
                                  ┌──────────────────────────────────────────────────────────┐
                                  │                   FASTAPI BACKEND CORE                   │
                                  │        API Routes / Router / Event Bus / State Store     │
                                  └───────┬────────────────────┬─────────────────────┬───────┘
                                          │                    │                     │
                     ┌────────────────────┘                    │                     └────────────────────┐
                     ▼                                         ▼                                          ▼
   ┌───────────────────────────────────┐     ┌───────────────────────────────────┐     ┌───────────────────────────────────┐
   │    LANGGRAPH AGENT WORKFLOW       │     │     QUANT & FUTURES ENGINES       │     │       ALPACA BROKER ADAPTER       │
   │  Orchestrator, Council, Arena,    │     │ Options Math, Greeks, Risk Caps,  │     │ Market Data, Option Chains,       │
   │  Guardian, Digital Twin Agents    │     │ Monte Carlo, Historical Bootstrap │     │ Paper Order Exec, Position Audit  │
   └─────────────────┬─────────────────┘     └─────────────────┬─────────────────┘     └─────────────────┬─────────────────┘
                     │                                         │                                         │
                     ▼                                         ▼                                         ▼
   ┌───────────────────────────────────┐     ┌───────────────────────────────────┐     ┌───────────────────────────────────┐
   │        GOOGLE GEMINI API          │     │          NUMPY / SCIPY            │     │       ALPACA PAPER TRADING        │
   │   gemini-3.6-flash (Primary)      │     │  Black-Scholes & Simulation Math  │     │   https://paper-api.alpaca.markets│
   │   gemini-3.5-flash-lite (Fallback)│     └───────────────────────────────────┘     └───────────────────────────────────┘
   └───────────────────────────────────┘
```

---

## 2. Directory Layout & Module Structure

```
TRADING/
├── app/
│   ├── __init__.py
│   ├── main.py                     # FastAPI application entry point & CORS
│   ├── config.py                   # Environment & Pydantic settings
│   ├── core/                       # Core system components
│   │   ├── security.py             # Credential validation & paper trading check
│   │   ├── events.py               # Real-time SSE / Event Publisher
│   │   └── database.py             # SQLite / PostgreSQL SQLModel setup
│   ├── models/                     # Shared Pydantic & SQLModel schemas
│   │   ├── domain.py               # Domain entities (Trade, Opportunity, Order)
│   │   ├── agent_schemas.py        # Validated LLM structured outputs
│   │   └── database_models.py      # Database ORM models
│   ├── services/                   # Service integrations
│   │   ├── alpaca_adapter.py       # Alpaca Paper Trading & Data API wrapper
│   │   ├── gemini_client.py        # Centralized Gemini LLM client with retry/rate-limit
│   │   └── storage_service.py      # State persistence service
│   ├── quant/                      # Deterministic Quantitative Engine
│   │   ├── options_math.py         # Black-Scholes pricing & Greeks math
│   │   ├── risk_engine.py          # Portfolio risk caps & position sizing
│   │   └── indicators.py           # Technical indicators (RSI, MACD, ATR, Volatility)
│   ├── futures/                    # Quantitative Futures Simulation Engine
│   │   ├── scenario_generator.py   # Historical Bootstrap & Monte Carlo simulator
│   │   ├── option_repricer.py      # Delta-Gamma-Vega option path repricing
│   │   └── evaluator.py            # Simulation statistics & outcome distribution
│   ├── agents/                     # LangGraph Agent Workflows
│   │   ├── graph.py                # Master LangGraph workflow graph definition
│   │   ├── orchestrator.py         # Orchestrator Node
│   │   ├── market_intelligence/    # Scout Sub-Agents (Price, News, Regime)
│   │   ├── council/                # Bull, Critic, Judge Sub-Agents
│   │   ├── strategist/             # Contract Scout, Strategy Builder, Risk Reviewer
│   │   ├── portfolio/              # Capital Allocator, Exposure Sub-Agents
│   │   ├── arena/                  # Aggressive, Patient, Adaptive, Alternative, Arena Judge
│   │   ├── guardian/               # Order, Thesis, Position Guardian Sub-Agents
│   │   └── evaluator/              # Digital Twin & Learning Sub-Agents
│   └── api/                        # REST API Routers
│       ├── system.py               # Health & status endpoints
│       ├── scanner.py              # Market scanning endpoints
│       ├── workflow.py             # Autopilot workflow control endpoints
│       ├── order.py                # Order & Position management
│       └── events.py               # SSE real-time streaming endpoint
├── tests/                          # Test Suite
│   ├── unit/                       # Quant math & model unit tests
│   ├── integration/                # Alpaca adapter & LLM integration tests
│   └── e2e/                        # End-to-end workflow tests
├── frontend/                       # React / Next.js / Vite Dashboard App
├── README.md
├── PROJECT_REQUIREMENTS.md
├── ARCHITECTURE.md
├── DEVELOPMENT_PLAN.md
├── STATUS.md
├── CONTEXT.md
├── RULES.md
├── DECISIONS.md
├── TRADING_MODEL.md
└── SIMULATION_MODEL.md
```

---

## 3. Data Flow & LangGraph State Schema

```python
class EdgeKeeperState(TypedDict):
    trading_config: Dict[str, Any]
    active_ticker: Optional[str]
    market_data: Optional[Dict[str, Any]]
    opportunity_candidate: Optional[Dict[str, Any]]
    council_debate: Optional[Dict[str, Any]]
    council_decision: Optional[str]  # APPROVE, WAIT, REJECT
    options_strategy: Optional[Dict[str, Any]]
    risk_approval: Optional[Dict[str, Any]]
    execution_proposals: List[Dict[str, Any]]  # 4 Specialist Proposals
    simulation_results: Optional[Dict[str, Any]] # Futures Engine outputs
    selected_execution_plan: Optional[Dict[str, Any]]
    alpaca_order: Optional[Dict[str, Any]]
    guardian_status: Optional[Dict[str, Any]]
    filled_position: Optional[Dict[str, Any]]
    digital_twin_result: Optional[Dict[str, Any]]
    post_trade_evaluation: Optional[Dict[str, Any]]
    logs: List[Dict[str, Any]]
```

---

## 4. Security & Paper Trading Bounds
- **Server-Side Credentials**: All Alpaca API keys (`ALPACA_API_KEY`, `ALPACA_SECRET_KEY`) and Gemini API key (`GEMINI_API_KEY`) reside exclusively in server-side environment configurations (`.env`).
- **Endpoint Enforcement**: Hardcoded check asserts `APCA_API_BASE_URL` contains `paper-api.alpaca.markets`. Any non-paper API target aborts process startup immediately.
