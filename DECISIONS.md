# EDGEKEEPER — ARCHITECTURAL DECISIONS RECORD (ADR)

## ADR-001: Three-Fold Alpaca Integration Architecture
**Date**: 2026-08-31  
**Status**: ACCEPTED  

### Context
EdgeKeeper requires a comprehensive integration with Alpaca's ecosystem for the Alpaca AI Trading Agents Hackathon.

### Decision
EdgeKeeper adopts a formal 3-Fold Alpaca Integration Model:
1. **Alpaca Trading API**: Core backend backbone (`AlpacaBrokerAdapter` & `AlpacaMarketDataAdapter`). Serves as the authoritative source for real paper trading execution state, positions, account balances, and market data.
2. **Alpaca Trading MCP Server**: Agent tool layer using `@alpaca-open-api/mcp`. Exposes structured Alpaca tools to AI agents, wrapped by EdgeKeeper's deterministic risk engine.
3. **Alpaca CLI**: Operational developer CLI (`scripts/alpaca_cli.py` & `./scripts/alpaca`) for developer health checks, paper account verification, market bar inspection, and smoke testing.

---

## ADR-002: Math Over Prompting & Risk Gate Guarantee
**Date**: 2026-08-31  
**Status**: ACCEPTED  

### Decision
LLMs perform high-level qualitative reasoning. Black-Scholes pricing, analytical Greeks ($\Delta, \Gamma, \Theta, \nu, \rho$), spread payoffs, Monte Carlo simulation, and position sizing risk ceilings are strictly calculated by deterministic Python code.
