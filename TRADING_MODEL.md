# EDGEKEEPER — TRADING & EXECUTION MODEL SPECIFICATION

## 1. Multi-Leg Vertical Options Spread Model
EdgeKeeper focuses on defined-risk vertical options spreads:
- **Bull Call Spread**: Buy Call ($K_1$), Sell Call ($K_2 > K_1$). Max Loss = Net Debit $\times 100$. Max Profit = $(K_2 - K_1 - \text{Net Debit}) \times 100$.
- **Bear Put Spread**: Buy Put ($K_2$), Sell Put ($K_1 < K_2$). Max Loss = Net Debit $\times 100$. Max Profit = $(K_2 - K_1 - \text{Net Debit}) \times 100$.

---

## 2. Three-Fold Alpaca Execution Architecture
1. **Alpaca Trading API Backbone**:
   - Executes multi-leg paper options orders via `AlpacaBrokerAdapter`.
   - Authoritative source for real paper positions, active orders, account buying power, and actual realized P&L.
2. **Alpaca MCP Server Tool Layer**:
   - Exposes structured Alpaca tools to AI agents via `AlpacaMCPService`.
   - Wrapped by EdgeKeeper's deterministic risk engine (`validate_trade_risk_limits`).
3. **Alpaca CLI Operational Layer**:
   - Operational CLI (`./scripts/alpaca`) for developer health checks, account status audits, order inspection, and smoke testing.
