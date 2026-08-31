# EDGEKEEPER: Trading Model & Options Strategy Specification

## 1. Supported Asset Universe
For initial hackathon operation, the asset universe is configured to high-volume, liquid assets with deep options chains:
- **Indices / ETFs**: `SPY`, `QQQ`
- **Single Stock Equities**: `AAPL`, `MSFT`, `NVDA`, `TSLA`

---

## 2. Core Options Strategies

### 2.1 Bull Call Spread (Bullish Thesis)
- **Structure**:
  - Buy 1 In-The-Money (ITM) or At-The-Money (ATM) Call ($K_1$)
  - Sell 1 Out-Of-The-Money (OTM) Call ($K_2$, where $K_2 > K_1$)
- **Payoff Math**:
  - Net Debit Paid = $\text{Ask}_{K_1} - \text{Bid}_{K_2}$
  - Max Loss = $\text{Net Debit Paid} \times 100 \times \text{Contracts}$
  - Max Profit = $[(K_2 - K_1) - \text{Net Debit Paid}] \times 100 \times \text{Contracts}$
  - Break-Even = $K_1 + \text{Net Debit Paid}$

### 2.2 Bear Put Spread (Bearish Thesis)
- **Structure**:
  - Buy 1 ITM or ATM Put ($K_2$)
  - Sell 1 OTM Put ($K_1$, where $K_1 < K_2$)
- **Payoff Math**:
  - Net Debit Paid = $\text{Ask}_{K_2} - \text{Bid}_{K_1}$
  - Max Loss = $\text{Net Debit Paid} \times 100 \times \text{Contracts}$
  - Max Profit = $[(K_2 - K_1) - \text{Net Debit Paid}] \times 100 \times \text{Contracts}$
  - Break-Even = $K_2 - \text{Net Debit Paid}$

---

## 3. Position Sizing & Portfolio Risk Controls (Code-Enforced)

```
                       ┌──────────────────────────────────────────────┐
                       │           USER RISK CONFIGURATION            │
                       │     Max Risk Per Trade: e.g. $500            │
                       │     Max Open Positions: e.g. 4               │
                       └──────────────────────┬───────────────────────┘
                                              │
                                              ▼
                       ┌──────────────────────────────────────────────┐
                       │         DETERMINISTIC CAPITAL ALLOCATOR      │
                       │                                              │
                       │                 User Risk Limit              │
                       │  Contracts = ──────────────────────────      │
                       │               Max Loss Per Contract          │
                       │                                              │
                       │  Capped by portfolio buying power & caps     │
                       └──────────────────────────────────────────────┘
```

- **Hard Trade Ceiling**: Maximum loss of any trade MUST NOT exceed `user_max_risk` (e.g. $500).
- **Portfolio Sector Limit**: Maximum 2 concurrent positions in the same sector (e.g. tech concentration check).
- **Drawdown Guard**: If active portfolio drawdown exceeds 10%, position sizes are automatically scaled down by 50%.
