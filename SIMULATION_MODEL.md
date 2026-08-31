# EDGEKEEPER: Futures Engine & Scenario Simulation Model

## 1. Core Purpose
The **Futures Engine** is a quantitative scenario simulation module. It tests competing execution strategies across 1,000 generated short-term market futures *before* sending an order to Alpaca Paper Trading.

> **Disclaimer**: The Futures Engine performs scenario sensitivity testing across plausible short-term paths. It does NOT predict exact future asset prices.

---

## 2. Scenario Generation Methodology

```
                               ┌─────────────────────────────────────────────────┐
                               │           MARKET SNAPSHOT & INDICATORS          │
                               │   Spot Price (S₀), Volatility (σ), Regime, Spread   │
                               └────────────────────────┬────────────────────────┘
                                                        │
                                                        ▼
                               ┌─────────────────────────────────────────────────┐
                               │           FUTURES SCENARIO GENERATOR            │
                               │   1. Historical Block Bootstrap                 │
                               │   2. Regime-Conditioned Monte Carlo Paths       │
                               │   3. Stress Scenarios & Volatility Spikes       │
                               │   4. Bid/Ask & Liquidity Models               │
                               └────────────────────────┬────────────────────────┘
                                                        │
                                                        ▼
                               ┌─────────────────────────────────────────────────┐
                               │           OPTION DECAY & REPRICING              │
                               │   Delta-Gamma-Vega Asset Path Option Replay     │
                               └────────────────────────┬────────────────────────┘
                                                        │
                                                        ▼
                               ┌─────────────────────────────────────────────────┐
                               │           EXECUTION ARENA REPLAY EVALUATION     │
                               │   Replay Aggressive, Patient, Adaptive, Alt.    │
                               │   Calculate Fill %, Slippage %, Edge Preserved  │
                               └─────────────────────────────────────────────────┘
```

### 2.1 Historical Block Bootstrap
Resamples short-term intraday return vectors from recent market periods with similar volatility regimes, preserving autocorrelations and volatility clustering.

### 2.2 Regime-Conditioned Monte Carlo
Generates asset price paths $S_t$ using Geometric Brownian Motion conditioned on current market regime:
$$dS_t = \mu_{\text{regime}} S_t dt + \sigma_{\text{regime}} S_t dW_t$$

### 2.3 Option Path Repricing
Short-horizon option spread values are repriced along simulated price paths $S_t$ using Delta-Gamma-Vega approximations:
$$\Delta V \approx \Delta \cdot \Delta S + \frac{1}{2} \Gamma \cdot (\Delta S)^2 + \Theta \cdot \Delta t + \nu \cdot \Delta \sigma$$

### 2.4 Execution Strategy Replay Metrics
For each of the 4 execution specialist proposals (Aggressive, Patient, Adaptive, Alternative Contract), the engine computes:
- **Fill Rate (%)**: Percentage of scenarios where the order filled before expiration/cancellation.
- **Average Entry Price ($)**: Mean realized limit entry price across filled scenarios.
- **Missed Trade Decay ($)**: Opportunity cost of unexecuted scenarios when price moves favorably without filling.
- **Execution Edge Preserved ($)**: Net advantage compared to immediate market-order execution.
