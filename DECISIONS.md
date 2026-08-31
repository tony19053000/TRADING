# EDGEKEEPER: Architecture & Design Decision Log

## Decision 001: Technology Stack Selection
- **Date**: 2026-08-31
- **Status**: ACCEPTED
- **Context**: Need a fast, type-safe, asynchronous python ecosystem for AI agent orchestration and mathematical execution combined with a modern UI.
- **Decision**:
  - **Backend**: Python 3.12, FastAPI, Pydantic v2, SQLModel/SQLite.
  - **Agent Framework**: LangGraph state graph.
  - **LLM Engine**: Google Gemini API (`gemini-3.6-flash` primary, `gemini-3.5-flash-lite` fallback).
  - **Broker**: Alpaca Paper Trading API (`alpaca-py`).
  - **Frontend**: React / Next.js with TypeScript & Tailwind CSS.
- **Consequences**: Standardized python environment, native integration with NumPy/SciPy for financial math.

---

## Decision 002: Options Strategy Scope for Hackathon V1
- **Date**: 2026-08-31
- **Status**: ACCEPTED
- **Context**: Supporting 15+ complex multi-leg options strategies in V1 increases test surface and risk of execution failures.
- **Decision**: Focus initial implementation strictly on two defined risk-defined vertical spread strategies:
  1. **Bull Call Spread** (Bullish thesis)
  2. **Bear Put Spread** (Bearish thesis)
- **Consequences**: Controlled max-loss calculations ($\text{Spread Width} - \text{Net Premium Paid}$), explicit break-even targets, clear Alpaca multi-leg execution testing.

---

## Decision 003: Deterministic vs Reasoning Boundary
- **Date**: 2026-08-31
- **Status**: ACCEPTED
- **Context**: LLMs are prone to arithmetic halluncinations and imprecise numerical outputs.
- **Decision**: LLMs perform qualitative reasoning, evidence synthesis, thesis debate, and market interpretation. Python quantitative code performs all option pricing, Black-Scholes Greeks, risk limits, position sizing, and Monte Carlo scenario generation.
- **Consequences**: 100% mathematically defensible risk boundaries and pricing statistics.
