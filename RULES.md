# EDGEKEEPER — SYSTEM RULES & BOUNDARY SPECIFICATION

## 1. Safety & Execution Boundary Rules
1. **PERMANENT PAPER TRADING LOCK**:
   - `PAPER_TRADING_ONLY=true` is hard-enforced.
   - `APCA_API_BASE_URL` MUST contain `paper-api.alpaca.markets`.
   - If a non-paper URL is detected, system MUST immediately raise `RuntimeError` and fail closed.

2. **THREE-FOLD ALPACA ARCHITECTURE**:
   - **Alpaca Trading API**: Core backend backbone (`AlpacaBrokerAdapter` & `AlpacaMarketDataAdapter`). Ground truth for paper positions, account info, market data, and actual fills P&L.
   - **Alpaca Trading MCP Server**: Agent tool layer (`@alpaca-open-api/mcp`) exposing structured Alpaca tools to AI agents.
   - **Alpaca CLI**: Operational developer CLI (`./scripts/alpaca`) for smoke testing, account inspection, and developer health checks.

3. **DETERMINISTIC RISK GATE AUTHORITATIVE RULE**:
   - LLMs and MCP tools CANNOT bypass EdgeKeeper risk controls.
   - All proposed trades MUST be audited and approved by `validate_trade_risk_limits` before order submission.

4. **"MATH OVER PROMPTING" GUARANTEE**:
   - LLMs handle reasoning; Python/SciPy code handles Black-Scholes pricing, analytical Greeks, vertical spread payoff math, and Monte Carlo path generation.
