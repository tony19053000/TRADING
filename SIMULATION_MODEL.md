# EDGEKEEPER — FUTURES SIMULATION & ARENA MODEL

## 1. Local 1,000 Futures Scenario Generator
The Futures Engine generates 1,000 plausible future spot price paths locally using NumPy to evaluate execution strategies **without sending 1,000 API calls to Alpaca**.

### Path Composition:
- **Historical Block Bootstrap (10%)**: Resamples historical log returns.
- **Regime-Conditioned Monte Carlo (80%)**: Geometric Brownian Motion conditioned on Market Regime Scout state.
- **Stress Scenarios (10%)**: Jump-diffusion market shock paths (+/- 5% to 15% gaps).

---

## 2. Real Alpaca Paper Fills vs. Simulation Isolation
- Futures Engine simulation results are used solely by the **Execution Arena Judge** to select the winning execution policy (Aggressive 6A, Patient 6B, Adaptive 6C, or Alternative 6D).
- Ground truth entry/exit prices, filled quantities, and trade P&L are strictly retrieved from **Alpaca Trading API** after paper order submission.
