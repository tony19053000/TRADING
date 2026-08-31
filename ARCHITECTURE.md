# EDGEKEEPER — SYSTEM ARCHITECTURE SPECIFICATION

```mermaid
graph TD
    A[Scout Agent 2A/2B/2C] -->|Candidate Opportunity| B[Opportunity Council 3A/3B/3C]
    B -->|Approved Thesis| C[Options Strategist 4A/4B/4C]
    C -->|Vertical Spread| D[Portfolio Risk Agent 5A/5B]
    D -->|Approved Sizing| E[Execution Arena 6A/6B/6C/6D]
    E -->|1,000 Futures Sim| F[Alpaca Trading API Backbone]
    F -->|Paper Orders & Fills| G[Guardian Agent 7A/7B/7C]
    F -->|Filled Trade| H[Digital Twin Counterfactual Benchmark]
    H -->|Post-Mortem| I[Evaluator & Learning Memory DB]
    
    subgraph Three-Fold Alpaca Architecture
        F[Alpaca Trading API - Core Backbone]
        J[Alpaca MCP Server - Agent Tool Layer]
        K[Alpaca CLI - Operational Developer Tool]
    end
```

---

## 1. Three-Fold Alpaca Architectural Topology

1. **Alpaca Trading API (Application Backbone)**:
   - Encapsulated in `AlpacaBrokerAdapter` & `AlpacaMarketDataAdapter` (`app/services/alpaca_adapter.py`).
   - Programmatic source of ground truth for paper account equity, buying power, positions, market bars, option chains, and real paper order fills.

2. **Alpaca Trading MCP Server (Agent Tool Layer)**:
   - Configured in `AlpacaMCPService` (`app/services/alpaca_mcp_service.py`) running `@alpaca-open-api/mcp`.
   - Exposes structured Alpaca tools (`alpaca_get_account`, `alpaca_get_positions`, `alpaca_get_market_bars`, `alpaca_get_option_chain`, `alpaca_submit_paper_order`) to AI agents.
   - Privileged trading tool calls are strictly wrapped by the EdgeKeeper deterministic risk engine (`validate_trade_risk_limits`).

3. **Alpaca CLI (Operational & Verification Tool)**:
   - Built as `./scripts/alpaca` (`scripts/alpaca_cli.py`).
   - Provides developer commands (`status`, `account`, `positions`, `orders`, `market`, `mcp-check`) for smoke testing, developer health checks, and sponsor-tool verification.

---

## 2. Technical Stack
- **Backend Framework**: Python 3.12+ with FastAPI, Pydantic v2, SQLModel, Uvicorn.
- **Multi-Agent Orchestration**: LangGraph State Machine Graph with SSE event streaming.
- **LLM Engine**: Google Gemini API (`gemini-3.6-flash` primary, `gemini-3.5-flash-lite` fallback) with deterministic Pydantic schema fallbacks.
- **Quantitative Engine**: NumPy, SciPy (Black-Scholes analytical option pricing & Greeks).
- **Frontend Dashboard**: React 18, Vite, TypeScript, Glassmorphic CSS Design System.
