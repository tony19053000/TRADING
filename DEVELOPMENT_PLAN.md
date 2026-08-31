# EDGEKEEPER: Master Development Plan & Phase Weights

## 1. Objective Phase Weight Distribution (100% Total)

| Phase | Title / Subsystem | Weight | Status |
|---|---|---|---|
| **Phase 0** | Project Analysis & Master Design | **4%** | **IN_PROGRESS** |
| **Phase 1** | Application Foundation (FastAPI, Schemas, CORS, SSE) | **4%** | PLANNED |
| **Phase 2** | Alpaca Foundation (Paper Broker & Data Adapters) | **5%** | PLANNED |
| **Phase 3** | Quantitative Foundation (Math Engine & Option Greeks) | **5%** | PLANNED |
| **Phase 4** | LangGraph + Orchestrator Foundation | **5%** | PLANNED |
| **Phase 5** | Market Intelligence System (Scouts) | **5%** | PLANNED |
| **Phase 6** | Opportunity Council (Bull, Critic, Judge) | **5%** | PLANNED |
| **Phase 7** | Options Strategist (Spread Builder) | **5%** | PLANNED |
| **Phase 8** | Portfolio & Risk Agent | **4%** | PLANNED |
| **Phase 9** | Futures Engine Foundation (Scenario Generator) | **6%** | PLANNED |
| **Phase 10** | Execution Policies (4 Specialist Agents) | **5%** | PLANNED |
| **Phase 11** | Execution Arena (Scenario Replay & Winner Selection) | **6%** | PLANNED |
| **Phase 12** | Real Alpaca Paper Order Execution | **5%** | PLANNED |
| **Phase 13** | Guardian Agent (Pending & Position Management) | **5%** | PLANNED |
| **Phase 14** | Digital Twin (Counterfactual Execution Benchmark) | **4%** | PLANNED |
| **Phase 15** | Evaluator + Learning Memory | **4%** | PLANNED |
| **Phase 16** | Complete Multi-Agent Orchestration | **5%** | PLANNED |
| **Phase 17** | Final UI / UX Command Center | **5%** | PLANNED |
| **Phase 18** | Observability & Audit System | **3%** | PLANNED |
| **Phase 19** | Financial & Simulation Validation | **2%** | PLANNED |
| **Phase 20** | Failure & Safety Testing | **2%** | PLANNED |
| **Phase 21** | End-to-End Demo Validation | **2%** | PLANNED |
| **Phase 22** | Hackathon Finalization & Submission Package | **3%** | PLANNED |
| **TOTAL** | | **100%** | |

---

## 2. Phase Execution Protocol
Every phase follows the strict **Coder → Reviewer** development cycle:

```
                  ┌────────────────────────────────────────┐
                  │          CODER / IMPLEMENTER           │
                  │   Implements code, runs tests & build   │
                  └───────────────────┬────────────────────┘
                                      │
                                      ▼
                  ┌────────────────────────────────────────┐
                  │           REVIEWER / TESTER            │
                  │  Independent verification & code audit  │
                  └─────────┬────────────────────┬─────────┘
                            │                    │
                   CHANGES REQUIRED          APPROVED
                            │                    │
                            ▼                    ▼
                  ┌──────────────────┐  ┌──────────────────┐
                  │ Coder fixes bugs │  │ Update Docs/Status│
                  │  & re-submits    │  │ Commit & Push Git│
                  └──────────────────┘  └──────────────────┘
```

---

## 3. Phase Definitions & Acceptance Criteria

### Phase 0: Project Analysis & Master Design
- **Deliverables**: Repository analysis, Git init, master documentation set (README, PROJECT_REQUIREMENTS, ARCHITECTURE, DEVELOPMENT_PLAN, STATUS, CONTEXT, RULES, DECISIONS, TRADING_MODEL, SIMULATION_MODEL, .env.example, .gitignore).
- **Acceptance Criteria**: Baseline documentation passes complete independent audit; initial Git commit recorded.

### Phase 1: Application Foundation
- **Deliverables**: FastAPI backend structure, Pydantic settings & config, SQLite/PostgreSQL setup, SSE event bus, initial router setup, basic tests.
- **Acceptance Criteria**: `uvicorn app.main:app` starts without errors, GET `/api/system/health` returns healthy JSON.

### Phase 2: Alpaca Foundation
- **Deliverables**: Alpaca Paper Trading REST adapter, option chain fetcher, quote/Greeks provider, error handling, rate limiting.
- **Acceptance Criteria**: Test suite retrieves real Alpaca paper account info and option chain snapshot for NVDA without errors.

### Phase 3: Quantitative Foundation
- **Deliverables**: Deterministic option pricing (Black-Scholes), Greeks calculation ($\Delta, \Gamma, \Theta, \nu$), spread payoff calculator, position sizing math, unit test suite.
- **Acceptance Criteria**: 100% test coverage for options math module using known analytical benchmarks.

### Phase 4: LangGraph + Orchestrator Foundation
- **Deliverables**: LangGraph graph setup, `EdgeKeeperState` definition, Gemini client wrapper, dummy node workflow state machine.
- **Acceptance Criteria**: LangGraph workflow successfully completes state transitions from START to END with dummy state.

### Phase 5: Market Intelligence System
- **Deliverables**: Price Action Scout, News/Event Scout, Market Regime Scout sub-agents, scanner API endpoint.
- **Acceptance Criteria**: System scans SPY/NVDA, returning validated structured candidate opportunities with real market data context.

### Phase 6: Opportunity Council
- **Deliverables**: Bull Agent, Critic Agent, Opportunity Judge sub-agents, debate state routing.
- **Acceptance Criteria**: Candidate opportunity is challenged in adversarial debate; Judge outputs structured decision (`APPROVE`, `WAIT`, `REJECT`).

### Phase 7: Options Strategist
- **Deliverables**: Contract Scout, Strategy Builder (Bull Call Spread & Bear Put Spread), Options Risk Reviewer sub-agents.
- **Acceptance Criteria**: Approved thesis transforms into validated spread structure with exact strikes, expiration, and max loss/reward math.

### Phase 8: Portfolio & Risk Agent
- **Deliverables**: Capital Allocator, Exposure Agent sub-agents, hard risk limit validation code.
- **Acceptance Criteria**: Position sizing mathematically capped to user risk limit; oversized/correlated trades rejected by risk layer.

### Phase 9: Futures Engine Foundation
- **Deliverables**: Historical Block Bootstrap resampler, Regime-Conditioned Monte Carlo generator, Stress Scenarios module, Delta-Gamma Option Repricer.
- **Acceptance Criteria**: Generator creates 1,000 reproducible scenario paths given market snapshot in $< 500$ ms.

### Phase 10: Execution Policies
- **Deliverables**: Aggressive, Patient, Adaptive, Alternative Contract specialist sub-agents + plan simulator.
- **Acceptance Criteria**: 4 specialists produce distinct execution proposals for the same trade input.

### Phase 11: Execution Arena
- **Deliverables**: Execution Arena Coordinator & Judge, Futures Engine scenario replay loop, distribution analytics, Arena visualizer backend.
- **Acceptance Criteria**: Arena simulates 4 plans across 1,000 futures and selects the most robust plan based on simulation evidence.

### Phase 12: Real Alpaca Paper Order Execution
- **Deliverables**: Order submission service, multi-leg options order payload builder, order status tracker, cancel/replace handlers.
- **Acceptance Criteria**: Selected execution strategy submits a real multi-leg PAPER options order to Alpaca and retrieves order ID.

### Phase 13: Guardian Agent
- **Deliverables**: Order Guardian, Thesis Guardian, Position Guardian sub-agents, live monitoring loop.
- **Acceptance Criteria**: Pending paper order is monitored; reprices or cancels automatically if price moves or thesis invalidates.

### Phase 14: Digital Twin
- **Deliverables**: Naive immediate market-order baseline definition, counterfactual execution replay, Edge Preserved ($) calculator.
- **Acceptance Criteria**: Closed trade yields auditable comparative analysis detailing EdgeKeeper vs Naive baseline execution.

### Phase 15: Evaluator + Learning Memory
- **Deliverables**: Digital Twin Analyst, Trade Reviewer, Learning Agent sub-agents, memory store (JSON/SQLite).
- **Acceptance Criteria**: Post-trade evaluation generates structured lessons stored for future agent retrieval.

### Phase 16: Complete Multi-Agent Orchestration
- **Deliverables**: End-to-end LangGraph graph binding all 8 primary agents and 21 sub-agents into an autonomous workflow.
- **Acceptance Criteria**: Complete trade lifecycle executes autonomously from discovery through learning loop.

### Phase 17: Final UI / UX Command Center
- **Deliverables**: 20 visual frontend dashboards/panels built in React/Next.js/Tailwind CSS with SSE live updates.
- **Acceptance Criteria**: Full UI communicates with backend in real time, displaying Council debates, Arena simulations, and active trades.

### Phase 18: Observability & Audit System
- **Deliverables**: Event timeline audit log, LLM request/response logging, simulation audit records, latency metrics.
- **Acceptance Criteria**: Every decision point in the trade lifecycle can be fully audited via `/api/audit` endpoints.

### Phase 19: Financial & Simulation Validation
- **Deliverables**: Numerical stability tests, Greeks calibration tests, edge-case financial validation.
- **Acceptance Criteria**: Quantitative tests verify zero numerical errors across extreme market volatility inputs.

### Phase 20: Failure & Safety Testing
- **Deliverables**: Network outage simulation, Alpaca API timeout handlers, rate limit fallback tests, LLM refusal recovery.
- **Acceptance Criteria**: System gracefully fails closed under API outages without crashing or making unsafe trades.

### Phase 21: End-to-End Demo Validation
- **Deliverables**: End-to-end demo execution run covering NVDA/AAPL trade lifecycle.
- **Acceptance Criteria**: Full end-to-end execution completes cleanly without manually fabricated mock data.

### Phase 22: Hackathon Finalization & Submission Package
- **Deliverables**: README polish, architecture diagrams, demo video script, repo cleanup, submission tagging.
- **Acceptance Criteria**: Repository is clean, fully documented, and ready for lablab.ai submission.
