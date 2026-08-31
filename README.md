# EDGEKEEPER 🛡️📈
### Autonomous AI Options Trading + Execution Intelligence System
**Built for the Alpaca AI Trading Agents Hackathon**

---

## 🌟 Executive Summary

**EDGEKEEPER** is a production-grade multi-agent autonomous options trading platform designed to eliminate multi-leg execution drag, slippage, and emotion in volatile markets.

While traditional trading bots execute naive static orders, **EDGEKEEPER** orchestrates **8 Primary Agents and 16 Specialist Sub-Agents** using a **LangGraph State Graph Engine**, simulating **1,000 hybrid futures price paths** to pit 4 competing execution specialists in a real-time **Execution Arena** before placing a single paper order.

---

## 🏛️ Core Architecture & Agent Hierarchy

```mermaid
graph TD
    A[Scout Agent 2A/2B/2C] -->|Candidate Opportunity| B[Opportunity Council 3A/3B/3C]
    B -->|Approved Thesis| C[Options Strategist 4A/4B/4C]
    C -->|Vertical Spread| D[Portfolio Risk Agent 5A/5B]
    D -->|Approved Allocation| E[Execution Arena 6A/6B/6C/6D]
    E -->|1,000 Futures Sim| F[Alpaca Paper Order Execution]
    F -->|Active Order| G[Guardian Agent 7A/7B/7C]
    F -->|Filled Trade| H[Digital Twin Counterfactual Benchmark]
    H -->|Post-Mortem| I[Evaluator & Learning Memory DB]
```

### The 8 Primary Agents & 16 Specialist Sub-Agents

1. **Market Intelligence System**: Price Action Scout (2A), News Sentiment Scout (2B), Market Regime Scout (2C).
2. **Opportunity Council**: Bull Advocate (3A), Bear Critic (3B), Opportunity Judge (3C).
3. **Options Strategist**: Contract Scout (4A), Vertical Spread Builder (4B), Quantitative Risk Reviewer (4C).
4. **Portfolio & Risk Agent**: Capital Sizing Allocator (5A), Portfolio Exposure Agent (5B).
5. **Execution Specialists & Arena**: Aggressive Specialist (6A), Patient Specialist (6B), Adaptive Specialist (6C), Alternative Contract Specialist (6D), Execution Arena Judge.
6. **Alpaca Paper Order Service**: Multi-leg paper execution engine.
7. **Guardian Agent**: Order Guardian (7A), Thesis Guardian (7B), Position Guardian (7C).
8. **Digital Twin & Evaluator**: Naive Baseline Counterfactual Engine, Evaluator Agent & SQLite Learning Memory Repository.

---

## ⚡ The EdgeKeeper Guarantee: Math Over Prompting

> **"AGENTS THINK, QUANT CODE CALCULATES, RISK CODE ENFORCES, ALPACA EXECUTES."**

LLMs are never permitted to perform manual options pricing, Greeks math, Monte Carlo path generation, or portfolio risk calculations.
- **Black-Scholes Analytical Pricing & Greeks**: Exact analytical pricing, Delta, Gamma, Theta, Vega, Rho.
- **Deterministic Risk Ceiling**: Position sizing formula $N_{\text{contracts}} = \min(\lfloor \frac{\text{user\_max\_risk}}{\text{max\_loss\_per\_contract}} \rfloor, \lfloor \frac{\text{buying\_power}}{\text{max\_loss\_per\_contract}} \rfloor)$ strictly overrides LLM outputs.
- **Paper Trading Safety Lock**: The system unconditionally asserts `APCA_API_BASE_URL` contains `paper-api.alpaca.markets` and aborts immediately if non-paper endpoints are detected.

---

## 🚀 Quickstart Guide

### Prerequisites
- Python 3.10+
- Node.js 18+

### 1. Backend Setup
```bash
# Activate virtual environment
source .venv/bin/activate

# Install dependencies (if not installed)
pip install -r requirements.txt

# Run pytest test suite (74 tests passing)
pytest -v

# Start FastAPI server
uvicorn app.main:app --reload --port 8000
```

### 2. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```
Open [http://localhost:5173](http://localhost:5173) in your browser to view the **Glassmorphic Command Center UI**.

### 3. Run Standalone Hackathon CLI Demo
```bash
./.venv/bin/python scripts/run_demo.py
```

---

## 📊 Evaluation & Verification

- **Backend Pytest Suite**: 74 / 74 tests passing (`pytest -v`).
- **Frontend Production Build**: Pass (`npm run build`).
- **Observability**: Live SSE broadcasts and structured SQLite audit timeline (`/api/audit/timeline`).
