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
| **Frontend Visual Source of Truth** | React 19, Vite 8, TypeScript 7, WebGL Noise Shader, Three.js 1,000-Node 3D Visualizer |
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

## 5. Frontend & UI Visual Source of Truth Map (`frontend/`)

```
frontend/
├── index.html                         # HTML root with Tailwind config & font definitions
├── package.json                       # React 19, Vite 8, TypeScript 7, Three.js
├── vite.config.ts                     # Proxy /api → localhost:8000
├── src/
│   ├── main.tsx                       # React root
│   ├── App.tsx                        # Main UI container & SSE event streaming
│   ├── index.css                      # Custom glass panels, cards, glow & scrollbar styling
│   └── components/
│       ├── CanvasShader.tsx           # WebGL Simplex 2D noise background shader
│       ├── SideNavBar.tsx             # 64-width glass navigation sidebar & history drawer
│       ├── NodeSimulation3D.tsx       # 1,000-node Three.js 3D simulation canvas
│       ├── ExecutionArenaPanel.tsx    # 400px Execution Arena right panel & context card
│       └── InlineAgentActivityCard.tsx# Live multi-agent activity & council debate feed
```

---

## 6. How to Run & Verify

```bash
# Backend API (port 8000)
./.venv/bin/uvicorn app.main:app --reload --port 8000

# Frontend Dashboard (port 5173 / 5174)
cd frontend && npm run dev

# Frontend Production Build
cd frontend && npm run build

# Full Test Suite (79/79 passing)
./.venv/bin/pytest -v

# Alpaca CLI Operations Check
./scripts/alpaca status
./scripts/alpaca mcp-check

# Live Hackathon Demo
./.venv/bin/python scripts/run_demo.py
```
