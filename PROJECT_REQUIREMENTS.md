# EDGEKEEPER: Project Requirements & System Specification

## 1. Master System Purpose & Vision
EdgeKeeper is an autonomous multi-agent options trading and execution intelligence platform built for the **Alpaca AI Trading Agents Hackathon**. The platform continuously scans a user-defined watchlist of liquid assets, identifies high-conviction trading opportunities, subjects each thesis to adversarial debate, converts approved theses into risk-bounded options structures (Bull Call Spreads / Bear Put Spreads), lets four specialized execution agents compete across 1,000 simulated market futures, submits the winning execution plan to Alpaca Paper Trading, monitors live orders/positions via an active Guardian agent, and evaluates execution performance against a naive counterfactual benchmark via a Digital Twin.

---

## 2. Mandatory Product Constraints & Boundaries
1. **Paper Trading Only**: The system strictly interfaces with Alpaca Paper Trading (`https://paper-api.alpaca.markets`). Live production real-money trading is strictly prohibited and hard-blocked in code.
2. **Gemini LLM Provider**: The primary reasoning engine uses Google Gemini API (`gemini-3.6-flash` as primary, `gemini-3.5-flash-lite` as optional free-tier fallback).
3. **Deterministic Financial Math**: LLMs reason over evidence, but **all** mathematical computations (option pricing, Greeks, Black-Scholes, Monte Carlo paths, portfolio risk caps, position sizing) are calculated deterministically by Python/NumPy/SciPy code.
4. **Structured Agent Inputs/Outputs**: Every LLM interaction producing or modifying workflow state must use strictly validated Pydantic schemas.

---

## 3. Detailed Agent Specification (8 Primary Agents / 29 Logical Roles)

### 3.1 Primary Agent 1: Orchestrator Agent
- **Role**: System Workflow Coordinator & State Router.
- **Implementation**: Built on LangGraph state machine graph.
- **Responsibilities**: Manages transition between scanner, council debate, options strategy builder, risk evaluation, execution arena, paper execution, order guardian, and post-trade evaluator.

### 3.2 Primary Agent 2: Market Intelligence Agent
- **Role**: Market Scanner & Opportunity Generator.
- **Sub-Agent 2A — Price Action Scout**: Detects unusual volume, momentum shifts, breakout patterns from Alpaca price streams.
- **Sub-Agent 2B — News / Event Scout**: Fetches relevant market/company news, earnings dates, macro announcements.
- **Sub-Agent 2C — Market Regime Scout**: Classifies market regime (`TRENDING_UP`, `TRENDING_DOWN`, `SIDEWAYS`, `HIGH_VOLATILITY`, `LOW_VOLATILITY`, `RISK_ON`, `RISK_OFF`).

### 3.3 Primary Agent 3: Opportunity Council
- **Role**: Adversarial Trade Thesis Tester.
- **Sub-Agent 3A — Bull / Advocate Agent**: Builds the strongest evidence-backed thesis supporting the trade.
- **Sub-Agent 3B — Bear / Critic Agent**: Challenges thesis, identifies false signals, late entry risks, event risks.
- **Sub-Agent 3C — Opportunity Judge**: Synthesizes Bull & Bear evidence, issuing structured decision: `APPROVE`, `WAIT`, or `REJECT`.

### 3.4 Primary Agent 4: Options Strategist Agent
- **Role**: Option Structure Constructor.
- **Sub-Agent 4A — Contract Scout**: Filters Alpaca option chains by expiration, liquidity (bid-ask spread), volume, open interest, and Greeks.
- **Sub-Agent 4B — Strategy Builder**: Constructs Bull Call Spreads or Bear Put Spreads matching user risk limits.
- **Sub-Agent 4C — Options Risk Reviewer**: Audits delta, gamma, theta, max profit/loss ratios, break-even targets.

### 3.5 Primary Agent 5: Portfolio & Risk Agent
- **Role**: Portfolio Exposure & Capital Protection.
- **Sub-Agent 5A — Capital Allocator**: Calculates exact contract count such that trade max loss $\le$ user risk limit (e.g. $500).
- **Sub-Agent 5B — Exposure Agent**: Enforces portfolio concentration limits, ticker limits, and sector correlation caps.

### 3.6 Primary Agent 6: Execution Arena Agent
- **Role**: Multi-Strategy Execution Competition & Judgment.
- **Sub-Agent 6A — Aggressive Execution Agent**: Prioritizes quick execution near ask/bid to prevent missing fast-moving trades.
- **Sub-Agent 6B — Patient Execution Agent**: Prioritizes mid-point limit price improvement, willing to miss trades to secure premium prices.
- **Sub-Agent 6C — Adaptive Execution Agent**: Dynamic repricing strategy starting patient, adjusting aggressively if opportunity decays.
- **Sub-Agent 6D — Alternative Contract Agent**: Evaluates nearby strikes/expirations where liquidity/spread friction is significantly lower.
- **Arena Coordinator & Judge**: Evaluates scenario replay outputs from the Futures Engine across all 4 proposals and selects the most robust strategy.

### 3.7 Primary Agent 7: Guardian Agent
- **Role**: Real-Time Order & Position Management.
- **Sub-Agent 7A — Order Guardian**: Monitors unfilled orders, deciding `WAIT`, `REPRICE`, or `CANCEL`.
- **Sub-Agent 7B — Thesis Guardian**: Continuously audits market conditions; cancels order if initial thesis invalidates.
- **Sub-Agent 7C — Position Guardian**: Manages active filled positions (`HOLD`, `TAKE_PROFIT`, `CUT_LOSS`, `EXIT`).

### 3.8 Primary Agent 8: Evaluator & Learning Agent
- **Role**: Post-Trade Counterfactual Benchmarking & Strategy Memory.
- **Sub-Agent 8A — Digital Twin Analyst**: Compares EdgeKeeper execution against a Naive Immediate Market-Order Baseline.
- **Sub-Agent 8B — Trade Reviewer**: Conducts post-trade post-mortem analyzing agent decisions, slippage, and timing.
- **Sub-Agent 8C — Learning Agent**: Stores empirical regime-execution performance records in vector/JSON store for future agent retrieval.

---

## 4. Quantitative & Futures Engine Requirements

### 4.1 Quantitative Engine
- Black-Scholes European Option Pricing & Greeks ($\Delta, \Gamma, \Theta, \nu, \rho$).
- Historical Volatility & Implied Volatility calculation.
- Portfolio VaR, position sizing, max loss/reward ratio enforcement.

### 4.2 Futures Engine (Scenario Generator)
- **Historical Block Bootstrap**: Resampling short-term return blocks preserving temporal autocorrelation.
- **Regime-Conditioned Monte Carlo**: Geometric Brownian Motion with regime-adjusted drift ($\mu$) and volatility ($\sigma$).
- **Stress Scenarios**: Adverse liquidity shocks, sudden market reversals, bid-ask spread widening.
- **Option Repricing Engine**: Delta-Gamma-Vega option value adjustment along generated asset paths.

---

## 5. Alpaca Integration Requirements
- REST API Integration (`alpaca-py` SDK / HTTP API) for:
  - Account details & buying power
  - Market data (Bar sets, quotes, option chains, Greeks)
  - Multi-leg options order submission
  - Order status, cancellation, and replacement/repricing
  - Active positions and portfolio history.

---

## 6. Target User Interface (20 Visual Views / Panels)
1. Dashboard Overview
2. Alpaca Connection & Account Status
3. Autopilot Configuration Panel
4. Live Agent Workspace (Real-time LangGraph status)
5. Market Scanner View
6. Opportunity Candidate Detail
7. Opportunity Council Debate Stream (Bull vs Critic)
8. Options Strategy Visualizer
9. Portfolio & Risk Monitor
10. Execution Arena Visualizer (4 Specialists Comparison)
11. Futures Simulation Distribution (1,000 paths chart)
12. Live Order Timeline
13. Guardian Monitor Panel
14. Active Positions Desk
15. Digital Twin Counterfactual Comparison
16. Trade Evaluation Report
17. Learning Memory Insights
18. Historical Trade Audit Log
19. Real-time Agent Activity Feed
20. System Configuration & Event Log
