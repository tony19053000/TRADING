# EDGEKEEPER — PROJECT REQUIREMENTS SPECIFICATION

## 1. Executive Summary & Product Objective
**EDGEKEEPER** is an autonomous AI options trading and execution intelligence platform built for the Alpaca AI Trading Agents Hackathon. The platform orchestrates 8 Primary Agents and 16 Specialist Sub-Agents over a LangGraph State Graph, executing quantitative Black-Scholes risk math and running 1,000 futures scenario simulations in an Execution Arena to optimize multi-leg options paper execution.

---

## 2. Mandatory Architectural Principles
1. **Three-Fold Alpaca Integration**:
   - **Alpaca Trading API (Core Backbone)**: Programmatic execution backbone (`AlpacaBrokerAdapter` and `AlpacaMarketDataAdapter`). Ground truth for real paper positions, account info, market data, and actual fills P&L.
   - **Alpaca Trading MCP Server (Agent Tool Layer)**: `@alpaca-open-api/mcp` tool server allowing AI agents to query account/market context via structured tools, wrapped by EdgeKeeper deterministic risk controls.
   - **Alpaca CLI (Developer / Operations / Verification Layer)**: Operational CLI (`scripts/alpaca_cli.py` & `./scripts/alpaca`) for developer health checks, paper account verification, market bar inspection, and smoke testing.
2. **"Math Over Prompting" Guarantee**:
   - LLMs provide market reasoning. Quantitative code calculates analytical Black-Scholes option pricing, exact Greeks ($\Delta, \Gamma, \Theta, \nu, \rho$), vertical spread payoffs, and Monte Carlo path distributions.
   - Sizing formula $N_{\text{contracts}} = \min(\lfloor \frac{\text{user\_max\_risk}}{\text{max\_loss}} \rfloor, \lfloor \frac{\text{buying\_power}}{\text{max\_loss}} \rfloor)$ strictly overrides LLM outputs.
3. **Paper Trading Safety Lock**:
   - EdgeKeeper strictly operates against Alpaca Paper Trading (`https://paper-api.alpaca.markets`).
   - If a non-paper API URL is detected, the system fails closed immediately with `RuntimeError`.
4. **Real P&L vs. Simulation Isolation**:
   - Futures Engine simulation results are strictly separated from actual Alpaca paper trading fills and P&L.

---

## 3. Core System Functional Requirements

### 3.1 Market Intelligence System
- Price Action Scout (2A), News Sentiment Scout (2B), and Market Regime Scout (2C) scan watchlists to produce structured `OpportunityCandidate` objects.

### 3.2 Opportunity Council
- Bull Advocate (3A) vs. Bear Critic (3B) adversarial debate, adjudicated by Opportunity Judge (3C).

### 3.3 Options Strategist
- Contract Scout (4A) filters liquid options chains; Strategy Builder (4B) constructs defined-risk Bull Call / Bear Put Spreads; Risk Reviewer (4C) validates payoff parameters.

### 3.4 Portfolio & Risk Agent
- Capital Sizing Allocator (5A) enforces position risk ceilings; Exposure Agent (5B) prevents ticker duplicates and position concentration.

### 3.5 Futures Engine & Execution Arena
- Generates 1,000 hybrid price paths locally using NumPy; evaluates 4 execution specialists (Aggressive 6A, Patient 6B, Adaptive 6C, Alternative 6D); selects the optimal execution plan via Arena Judge.

### 3.6 Alpaca Paper Order Execution & Guardian Agent
- Submits multi-leg paper orders via Alpaca Trading API; Order Guardian (7A), Thesis Guardian (7B), and Position Guardian (7C) monitor fills, reprice limit orders, or cancel stale orders.

### 3.7 Digital Twin Counterfactual Benchmark & Evaluator Memory
- Replays trade against Naive Market Order baseline to calculate Execution Alpha (bps) and Edge Preserved ($); Post-trade Evaluator records lessons in SQLite learning memory.
