# EDGEKEEPER: Permanent Engineering Rules & Safety Protocols

## 1. Safety & Boundary Rules
1. **PAPER TRADING ONLY**: Under no circumstances shall real-money production brokerage endpoints be invoked. The base URL must always point to Alpaca Paper Trading (`https://paper-api.alpaca.markets`).
2. **SECRET MANAGEMENT**: Secret keys (`ALPACA_API_KEY`, `ALPACA_SECRET_KEY`, `GEMINI_API_KEY`) must NEVER be committed to Git, logged to stdout/stderr, written into documentation, or exposed to frontend client bundles. All secrets must be loaded via server-side `.env`.
3. **NO GUESSING MATHEMATICS**: LLMs must never be instructed to perform complex mathematical calculations (Greeks, pricing, risk limits, Monte Carlo paths). All quantitative values must be computed using deterministic Python code (`numpy`, `scipy`, `pandas`).

---

## 2. LLM Provider Rules (Gemini Free Tier)
1. **Primary Model**: Use `gemini-3.6-flash` for all primary reasoning agent roles.
2. **Fallback Model**: Use `gemini-3.5-flash-lite` for lightweight summarization or high-volume non-critical sub-agent tasks.
3. **No Paid Upgrades**: The system must operate within free tier limits. Centralized client wrappers must implement exponential backoff, rate-limit retry logic, and request queueing.
4. **Conditional Activation**: Agents must only be invoked when required by the workflow state (e.g. if Opportunity Council rejects a trade, stop execution immediately; do not invoke Options Strategist or Execution Arena).

---

## 3. Engineering & Workflow Rules
1. **Coder → Reviewer Workflow**: Every development step follows two distinct roles:
   - **Coder**: Implements code, writes tests, runs build. Cannot approve its own work.
   - **Reviewer**: Independently verifies implementation, checks math/security/agent boundaries, and issues `APPROVED` or `CHANGES REQUIRED`.
2. **Phase Completion Rule**: A phase is complete ONLY when all acceptance criteria pass, code builds without errors, unit tests pass, and Reviewer returns `APPROVED`.
3. **No Scope Creep / No Hallucinated Data**: All market claims, quotes, news, and prices must originate from genuine Alpaca API responses.
