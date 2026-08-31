# EDGEKEEPER: Autonomous AI Options Trading + Execution Intelligence System

> **Alpaca AI Trading Agents Hackathon Submission**  
> *Protecting Trading Edge Through Scenario-Tested Execution Intelligence*

---

## 🚀 Overview

**EdgeKeeper** is an autonomous multi-agent options trading platform designed to solve a critical real-world problem:

> *A theoretically great trading idea often becomes a losing trade because of execution friction (wide bid/ask spreads, illiquidity, poor contract selection, chasing moving markets, and bad entry timing).*

Most trading bots focus solely on **"WHAT SHOULD I TRADE?"**  
EdgeKeeper goes further by also answering:

- **IS THIS TRADE STILL WORTH TAKING AFTER EXECUTION FRICTION?**
- **WHICH OPTIONS STRUCTURE EXPRESSES THE IDEA BEST?**
- **HOW SHOULD THE ORDER BE EXECUTED?**
- **WHICH EXECUTION METHOD IS MOST ROBUST ACROSS PLAUSIBLE NEAR-TERM MARKET FUTURES?**
- **SHOULD WE WAIT, REPRICE, SWITCH CONTRACTS, CANCEL, HOLD, OR EXIT?**

---

## ⚡ Core Architecture Philosophy

```
  ┌─────────────────┐       ┌────────────────────────┐       ┌───────────────────────────┐       ┌───────────────────────┐
  │   AI REASONING  │  ───► │  DETERMINISTIC MATH   │  ───► │ FUTURES SCENARIO ENGINE   │  ───► │ ALPACA PAPER BROKER   │
  │ (LangGraph +    │       │ (NumPy/SciPy Options   │       │ (Historical Bootstrap +   │       │ (Real Data & Paper    │
  │  Gemini Flash)  │       │  Greeks & Risk Limits) │       │  Monte Carlo Replay)      │       │  Execution)           │
  └─────────────────┘       └────────────────────────┘       └───────────────────────────┘       └───────────────────────┘
```

---

## 🌟 The 3 Signature "WOW" Moments

1. **Opportunity Council (Adversarial Thesis Testing)**:
   - The **Bull Agent** builds the strongest evidence-backed case for a candidate trade.
   - The **Critic Agent** aggressively seeks reasons to reject or wait.
   - The **Opportunity Judge** issues a structured decision (`APPROVE`, `WAIT`, or `REJECT`) based strictly on evidence.

2. **Execution Arena + Futures Engine (4 Specialists Compete Across 1,000 Futures)**:
   - Four execution specialists (**Aggressive**, **Patient**, **Adaptive**, **Alternative Contract**) propose distinct execution plans.
   - The quantitative **Futures Engine** replays all 4 plans across 1,000 scenario paths (bootstrap returns, regime-conditioned Monte Carlo, liquidity stress tests).
   - The **Execution Arena Judge** selects the most robust plan based on simulation evidence.

3. **Guardian + Digital Twin (Live Risk Management & Edge Preservation)**:
   - The **Guardian Agent** continuously monitors pending orders and active positions, repricing or cancelling if thesis decays.
   - The **Digital Twin** performs a post-trade counterfactual replay comparing EdgeKeeper's execution against a naive immediate market-order baseline, explicitly measuring **Edge Preserved ($)**.

---

## 🤖 8 Primary Agents / 29 Logical Roles

1. **Orchestrator Agent**: LangGraph state workflow manager & event router.
2. **Market Intelligence Agent**: Supervises Price Action Scout, News/Event Scout, and Market Regime Scout.
3. **Opportunity Council**: Supervises Bull Agent, Critic Agent, and Opportunity Judge.
4. **Options Strategist Agent**: Supervises Contract Scout, Strategy Builder (Bull Call / Bear Put Spreads), and Options Risk Reviewer.
5. **Portfolio & Risk Agent**: Supervises Capital Allocator and Exposure Agent (hard risk ceilings).
6. **Execution Arena Agent**: Supervises Aggressive, Patient, Adaptive, and Alternative Contract Specialists + Arena Judge.
7. **Guardian Agent**: Supervises Order Guardian, Thesis Guardian, and Position Guardian.
8. **Evaluator & Learning Agent**: Supervises Digital Twin Analyst, Trade Reviewer, and Learning Agent.

---

## 🛡️ Paper Trading Boundary & Safety

> [!IMPORTANT]
> EdgeKeeper strictly operates in **PAPER TRADING ONLY** mode via Alpaca Paper Trading keys. Real-money live trading is disabled by default and hard-blocked in code.

---

## 🛠️ Technology Stack

- **Backend**: Python 3.12, FastAPI, LangGraph, Pydantic v2, SSE / WebSockets
- **LLM Engine**: Google Gemini API (`gemini-3.6-flash` primary model, `gemini-3.5-flash-lite` fallback model)
- **Quantitative Engine**: NumPy, SciPy, Pandas (Black-Scholes, Greeks, Risk Math)
- **Broker Integration**: Alpaca Trading API & Alpaca Data API
- **Frontend**: React / Next.js, TypeScript, Tailwind CSS (Glassmorphism dark UI)
- **Database**: SQLite / PostgreSQL (SQLModel / SQLAlchemy)

---

## 🏃 Quickstart Guide

### 1. Environment Setup
```bash
# Copy example environment configuration
cp .env.example .env

# Edit .env and supply your Alpaca Paper API Keys and Gemini API Key
```

### 2. Backend Setup
```bash
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

---

## 📊 Paper Trading Disclaimer

EdgeKeeper evaluates options trading strategies and execution algorithms using Alpaca Paper Trading and historical market simulation. Past simulated execution performance does not guarantee future live execution results.
