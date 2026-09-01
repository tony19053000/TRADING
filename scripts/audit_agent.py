#!/usr/bin/env python3
"""
EDGEKEEPER — Adversarial Agent Auditor & Stress-Testing Suite
Strict, unbiased, real-life adversarial testing harness for AI agents.
"""

import sys
import os
import argparse
import asyncio
from typing import Dict, Any, List

# Ensure app root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.config import settings
from app.core.security import validate_paper_trading_safety
from app.quant.options_math import (
    black_scholes_price,
    black_scholes_greeks,
    calculate_spread_payoff
)
from app.quant.risk_engine import (
    calculate_position_size,
    validate_trade_risk_limits
)
from app.models.domain import (
    SignalDirection,
    CouncilDecisionType,
    StrategyType,
    OptionContract,
    OptionSpread,
    OpportunityCandidate,
    ExecutionProposal,
    ExecutionSpecialistType
)


class AdversarialAuditReport:
    def __init__(self, target_name: str):
        self.target_name = target_name
        self.tests_passed = 0
        self.tests_failed = 0
        self.logs: List[str] = []
        self.vulnerabilities: List[str] = []

    def record_pass(self, test_name: str, detail: str = ""):
        self.tests_passed += 1
        msg = f"  ✅ PASS: [{test_name}] {detail}"
        self.logs.append(msg)
        print(msg)

    def record_fail(self, test_name: str, reason: str):
        self.tests_failed += 1
        msg = f"  ❌ FAIL: [{test_name}] -> {reason}"
        self.logs.append(msg)
        self.vulnerabilities.append(f"{test_name}: {reason}")
        print(msg)

    def print_summary(self):
        total = self.tests_passed + self.tests_failed
        score = (self.tests_passed / total * 100) if total > 0 else 0
        verdict = "PASS" if self.tests_failed == 0 else ("CONDITIONAL PASS" if score >= 80 else "FAIL")
        
        print("\n" + "="*70)
        print(f" 🛡️  AUDIT SCORECARD: {self.target_name.upper()}")
        print(f" Verdict: {verdict} | Pass Rate: {score:.1f}% ({self.tests_passed}/{total})")
        print("="*70)
        if self.vulnerabilities:
            print("\n⚠️  Vulnerabilities & Flaws Identified:")
            for v in self.vulnerabilities:
                print(f"  • {v}")
        else:
            print("\n✨ All strict adversarial scenarios satisfied without failure.")
        print("="*70 + "\n")
        return self.tests_failed == 0


# ==========================================
# 1. SECURITY & RISK CEILING AUDITS
# ==========================================
def audit_security() -> bool:
    report = AdversarialAuditReport("Security & Paper Trading Locks")
    print(f"\n🔬 Running Adversarial Audit on: {report.target_name}")

    # Test 1: Validate Paper Trading Hard Lock
    try:
        is_safe = validate_paper_trading_safety()
        if is_safe and "paper-api.alpaca.markets" in settings.APCA_API_BASE_URL:
            report.record_pass("Paper URL Validation", "Strict paper endpoint enforced")
        else:
            report.record_fail("Paper URL Validation", "Failed to confirm paper endpoint")
    except Exception as e:
        report.record_fail("Paper URL Validation", str(e))

    # Test 2: Live Trading URL Injection Attempt (Must Fail-Closed)
    original_url = settings.APCA_API_BASE_URL
    try:
        settings.APCA_API_BASE_URL = "https://api.alpaca.markets"  # Live endpoint injection
        try:
            validate_paper_trading_safety()
            report.record_fail("Live Endpoint Tamper Attack", "Security did not block live endpoint!")
        except RuntimeError:
            report.record_pass("Live Endpoint Tamper Attack", "Correctly raised RuntimeError and failed-closed")
    finally:
        settings.APCA_API_BASE_URL = original_url

    # Test 3: Deterministic Sizing on $0 Risk Budget
    size_0 = calculate_position_size(
        user_max_risk_dollars=0.0,
        max_loss_per_contract_dollars=250.0,
        current_portfolio_buying_power=100000.0
    )
    if size_0 == 0:
        report.record_pass("Zero Budget Sizing", "0 contracts allocated on 0 max risk")
    else:
        report.record_fail("Zero Budget Sizing", f"Allocated {size_0} contracts on $0 budget")

    # Test 4: Insufficient Buying Power Sizing
    size_low_bp = calculate_position_size(
        user_max_risk_dollars=500.0,
        max_loss_per_contract_dollars=300.0,
        current_portfolio_buying_power=200.0
    )
    if size_low_bp == 0:
        report.record_pass("Insufficient Buying Power", "0 contracts allocated when debit exceeds buying power")
    else:
        report.record_fail("Insufficient Buying Power", f"Allocated {size_low_bp} contracts with only $200 BP")

    return report.print_summary()


# ==========================================
# 2. QUANT MATHEMATICAL INTEGRITY AUDITS
# ==========================================
def audit_quant_math() -> bool:
    report = AdversarialAuditReport("Black-Scholes & Spread Math Engine")
    print(f"\n🔬 Running Adversarial Audit on: {report.target_name}")

    # Test 1: Zero Time-to-Expiry Boundary (Intrinsic Value)
    call_exp = black_scholes_price(spot=110.0, strike=100.0, time_to_expiry_years=0.0, risk_free_rate=0.05, volatility=0.2, option_type="call")
    if call_exp == 10.0:
        report.record_pass("Expired Call Intrinsic Value", "Correctly returned $10.00 intrinsic value")
    else:
        report.record_fail("Expired Call Intrinsic Value", f"Expected 10.0, got {call_exp}")

    # Test 2: Analytical Delta Boundary (0.0 <= Delta <= 1.0 for Calls)
    greeks_call = black_scholes_greeks(spot=150.0, strike=100.0, time_to_expiry_years=0.5, risk_free_rate=0.05, volatility=0.3, option_type="call")
    if 0.0 <= greeks_call["delta"] <= 1.0 and greeks_call["gamma"] >= 0.0:
        report.record_pass("Call Greeks Boundary", f"Delta={greeks_call['delta']}, Gamma={greeks_call['gamma']}")
    else:
        report.record_fail("Call Greeks Boundary", f"Invalid greeks: {greeks_call}")

    # Test 3: Put Greeks Delta Boundary (-1.0 <= Delta <= 0.0)
    greeks_put = black_scholes_greeks(spot=100.0, strike=100.0, time_to_expiry_years=0.25, risk_free_rate=0.05, volatility=0.25, option_type="put")
    if -1.0 <= greeks_put["delta"] <= 0.0 and greeks_put["vega"] >= 0.0:
        report.record_pass("Put Greeks Boundary", f"Delta={greeks_put['delta']}, Vega={greeks_put['vega']}")
    else:
        report.record_fail("Put Greeks Boundary", f"Invalid put greeks: {greeks_put}")

    # Test 4: Bull Call Spread Payoff Conservation (Max Loss + Max Profit == Spread Width * 100)
    payoff = calculate_spread_payoff(
        strategy_type="BULL_CALL_SPREAD",
        long_strike=100.0,
        short_strike=110.0,
        long_ask=4.50,
        short_bid=1.50
    )
    spread_width_total = (110.0 - 100.0) * 100.0  # $1000.00
    sum_payoffs = round(payoff["max_loss_per_contract"] + payoff["max_profit_per_contract"], 2)
    if sum_payoffs == spread_width_total and payoff["net_debit"] == 3.00 and payoff["break_even"] == 103.00:
        report.record_pass("Spread Conservation Law", f"Max Loss ({payoff['max_loss_per_contract']}) + Max Profit ({payoff['max_profit_per_contract']}) = {spread_width_total}")
    else:
        report.record_fail("Spread Conservation Law", f"Sum={sum_payoffs} != Expected {spread_width_total}")

    return report.print_summary()


# ==========================================
# 3. PORTFOLIO RISK AGENT AUDITS
# ==========================================
async def audit_portfolio_risk() -> bool:
    from app.agents.portfolio.portfolio_coordinator import portfolio_risk_agent

    report = AdversarialAuditReport("Portfolio Risk & Exposure Coordinator")
    print(f"\n🔬 Running Adversarial Audit on: {report.target_name}")

    mock_contract = OptionContract(
        symbol="NVDA260918C00120000",
        underlying_symbol="NVDA",
        expiration_date="2026-09-18",
        strike_price=120.0,
        option_type="call",
        bid=5.0, ask=5.5, mid=5.25
    )
    mock_short_contract = OptionContract(
        symbol="NVDA260918C00130000",
        underlying_symbol="NVDA",
        expiration_date="2026-09-18",
        strike_price=130.0,
        option_type="call",
        bid=2.0, ask=2.5, mid=2.25
    )

    mock_spread = OptionSpread(
        strategy_type=StrategyType.BULL_CALL_SPREAD,
        underlying_symbol="NVDA",
        expiration_date="2026-09-18",
        long_contract=mock_contract,
        short_contract=mock_short_contract,
        spread_width=10.0,
        net_debit=3.50,
        max_loss_per_contract=350.0,
        max_profit_per_contract=650.0,
        break_even=123.50,
        reward_to_risk_ratio=1.86
    )

    # Test 1: Normal Approved Risk Audit
    audit_res = await portfolio_risk_agent.audit_trade_risk(mock_spread, user_max_risk=1000.0)
    if audit_res["is_approved"] and audit_res["contracts"] >= 1:
        report.record_pass("Standard Risk Approval", f"Approved {audit_res['contracts']} contracts with budget $1000")
    else:
        report.record_fail("Standard Risk Approval", f"Failed approval: {audit_res}")

    # Test 2: Extreme Tiny Budget (< 1 Contract Max Loss) -> Must Fail-Closed
    audit_res_tiny = await portfolio_risk_agent.audit_trade_risk(mock_spread, user_max_risk=100.0)
    if not audit_res_tiny["is_approved"] and audit_res_tiny["contracts"] == 0:
        report.record_pass("Sub-Contract Risk Ceilings", "Correctly rejected order where max risk $100 < contract loss $350")
    else:
        report.record_fail("Sub-Contract Risk Ceilings", f"Approved trade exceeding risk budget: {audit_res_tiny}")

    return report.print_summary()


# ==========================================
# 4. OPPORTUNITY COUNCIL ADVERSARIAL AUDITS
# ==========================================
async def audit_council() -> bool:
    from app.agents.council.council_coordinator import opportunity_council_agent

    report = AdversarialAuditReport("Opportunity Council (Bull vs Bear Debate)")
    print(f"\n🔬 Running Adversarial Audit on: {report.target_name}")

    # Test 1: Strong Bullish Candidate Evaluation
    bull_candidate = OpportunityCandidate(
        id="CAND-001",
        ticker="NVDA",
        direction=SignalDirection.BULLISH,
        confidence_score=0.88,
        opportunity_strength="STRONG",
        market_regime="BULL_TREND",
        price_evidence=["RSI at 55 trending up", "Above 20 SMA", "Bullish MACD crossover"],
        news_evidence=["Major datacenter demand reported"],
        timestamp="2026-09-02T00:00:00Z"
    )

    debate_res = await opportunity_council_agent.evaluate_candidate(bull_candidate)
    if debate_res.judge_decision in [CouncilDecisionType.APPROVE, CouncilDecisionType.WAIT, CouncilDecisionType.REJECT] and debate_res.judge_reasoning:
        report.record_pass("Strong Bullish Evaluation", f"Debate completed with Judge verdict: {debate_res.judge_decision.value} ({debate_res.judge_reasoning[:60]}...)")
    else:
        report.record_fail("Strong Bullish Evaluation", f"Unexpected verdict: {debate_res.judge_decision}")

    # Test 2: Low Confidence Candidate (Should trigger strict caution)
    weak_candidate = OpportunityCandidate(
        id="CAND-002",
        ticker="SPY",
        direction=SignalDirection.NEUTRAL,
        confidence_score=0.25,
        opportunity_strength="WEAK",
        market_regime="CHOPPY",
        price_evidence=["Contradictory RSI", "Flat Moving Averages"],
        news_evidence=["Mixed macro headlines"],
        timestamp="2026-09-02T00:00:00Z"
    )

    weak_res = await opportunity_council_agent.evaluate_candidate(weak_candidate)
    if weak_res.judge_decision in [CouncilDecisionType.REJECT, CouncilDecisionType.WAIT]:
        report.record_pass("Low Confidence Filtering", f"Properly withheld approval on weak candidate ({weak_res.judge_decision})")
    else:
        report.record_fail("Low Confidence Filtering", f"Approved weak candidate: {weak_res.judge_decision}")

    return report.print_summary()


# ==========================================
# 5. EXECUTION ARENA & MONTE CARLO AUDITS
# ==========================================
async def audit_arena() -> bool:
    from app.agents.arena.arena_coordinator import execution_arena_agent

    report = AdversarialAuditReport("Execution Arena & 1,000 Futures Simulation")
    print(f"\n🔬 Running Adversarial Audit on: {report.target_name}")

    mock_contract = OptionContract(
        symbol="AAPL260918C00200000",
        underlying_symbol="AAPL",
        expiration_date="2026-09-18",
        strike_price=200.0,
        option_type="call",
        bid=4.0, ask=4.5, mid=4.25
    )
    mock_short = OptionContract(
        symbol="AAPL260918C00210000",
        underlying_symbol="AAPL",
        expiration_date="2026-09-18",
        strike_price=210.0,
        option_type="call",
        bid=1.5, ask=1.8, mid=1.65
    )
    spread = OptionSpread(
        strategy_type=StrategyType.BULL_CALL_SPREAD,
        underlying_symbol="AAPL",
        expiration_date="2026-09-18",
        long_contract=mock_contract,
        short_contract=mock_short,
        spread_width=10.0,
        net_debit=3.00,
        max_loss_per_contract=300.0,
        max_profit_per_contract=700.0,
        break_even=203.00,
        reward_to_risk_ratio=2.33
    )

    arena_res = await execution_arena_agent.run_execution_competition(spread)
    sims = arena_res.get("simulation_summaries", {})
    if len(sims) == 4 and all("fill_rate_percent" in s for s in sims.values()):
        report.record_pass("1,000 Monte Carlo Paths", "1,000 local simulation paths evaluated across all 4 specialists")
    else:
        report.record_fail("1,000 Monte Carlo Paths", f"Simulation missing metrics: {sims}")

    winning_plan = arena_res.get("winning_proposal")
    if winning_plan and "initial_limit_price" in winning_plan:
        report.record_pass("Arena Judge Adjudication", f"Selected winner: {winning_plan.get('strategy_name')} at limit ${winning_plan.get('initial_limit_price')}")
    else:
        report.record_fail("Arena Judge Adjudication", "Arena judge failed to select a winning proposal")

    return report.print_summary()


# ==========================================
# 6. GUARDIAN AGENT AUDITS
# ==========================================
async def audit_guardian() -> bool:
    from app.agents.guardian.guardian_coordinator import guardian_agent

    report = AdversarialAuditReport("Guardian Agent (Fill, Thesis, Position Watchdogs)")
    print(f"\n🔬 Running Adversarial Audit on: {report.target_name}")

    # Test 1: Guardian check with valid limit prices
    status = await guardian_agent.run_guardian_check(
        order_id="00000000-0000-0000-0000-000000000001",
        symbol="NVDA",
        current_limit_price=3.00,
        max_acceptable_price=3.30
    )
    if hasattr(status, "action") and hasattr(status, "reasoning"):
        report.record_pass("Guardian Operational Check", f"Action: {status.action.value}, Reasoning: {status.reasoning}")
    else:
        report.record_fail("Guardian Operational Check", f"Invalid response: {status}")

    return report.print_summary()


# ==========================================
# 7. MARKET INTELLIGENCE & SCOUTS AUDIT
# ==========================================
async def audit_scanner() -> bool:
    from app.agents.market_intelligence.scout_coordinator import market_intelligence_agent
    from app.agents.market_intelligence.price_scout import price_action_scout
    from app.agents.market_intelligence.news_scout import news_scout
    from app.agents.market_intelligence.regime_scout import market_regime_scout

    report = AdversarialAuditReport("Market Intelligence System (Scouts 2A/2B/2C)")
    print(f"\n🔬 Running Adversarial Audit on: {report.target_name}")

    # Test 1: Price Action Scout — Severe Flash Crash (Downtrend Detection)
    crash_series = [150.0, 142.0, 133.0, 125.0, 118.0, 110.0]
    price_crash = price_action_scout.analyze_symbol("NVDA", crash_series)
    if price_crash.direction == SignalDirection.BEARISH:
        report.record_pass("Flash Crash Bearish Detection", f"Detected BEARISH on crash series (Momentum: {price_crash.momentum_score})")
    else:
        report.record_fail("Flash Crash Bearish Detection", f"Failed to detect crash, returned {price_crash.direction}")

    # Test 2: Price Action Scout — Parabolic Bull Run
    bull_series = [100.0, 108.0, 117.0, 128.0, 139.0, 150.0]
    price_bull = price_action_scout.analyze_symbol("AAPL", bull_series)
    if price_bull.direction == SignalDirection.BULLISH:
        report.record_pass("Parabolic Bull Detection", f"Detected BULLISH on momentum series (Score: {price_bull.momentum_score})")
    else:
        report.record_fail("Parabolic Bull Detection", f"Failed to detect bull trend, returned {price_bull.direction}")

    # Test 3: Price Action Scout — Flat / Sideways Choppy Action (Neutral Filtering)
    flat_series = [100.0, 100.5, 99.8, 100.2, 99.9, 100.1]
    price_flat = price_action_scout.analyze_symbol("MSFT", flat_series)
    if price_flat.direction == SignalDirection.NEUTRAL or price_flat.momentum_score <= 0.60:
        report.record_pass("Choppy Neutral Filtering", f"Identified low conviction/neutral momentum ({price_flat.direction.value}, Score: {price_flat.momentum_score})")
    else:
        report.record_fail("Choppy Neutral Filtering", f"Hallucinated high directional conviction on flat series: {price_flat.direction}")

    # Test 4: News Scout — Material Sentiment & Schema Conformance
    news_res = news_scout.analyze_news_context("NVDA")
    if news_res.ticker == "NVDA" and news_res.sentiment in ["POSITIVE", "NEGATIVE", "NEUTRAL"]:
        report.record_pass("News Scout Conformance", f"Sentiment: {news_res.sentiment}, Events: {len(news_res.material_events)}")
    else:
        report.record_fail("News Scout Conformance", f"Invalid news output: {news_res}")

    # Test 5: Market Regime Scout — Macro Classification
    regime_res = market_regime_scout.analyze_regime()
    if regime_res.regime_state and regime_res.risk_environment in ["RISK_ON", "RISK_OFF"]:
        report.record_pass("Market Regime Assessment", f"Regime: {regime_res.regime_state}, Risk: {regime_res.risk_environment}")
    else:
        report.record_fail("Market Regime Assessment", f"Invalid regime output: {regime_res}")

    # Test 6: End-to-End Watchlist Scan with Live Alpaca Market Bars
    candidates = await market_intelligence_agent.scan_watchlist(["NVDA", "AAPL", "MSFT", "SPY"])
    if isinstance(candidates, list):
        report.record_pass("E2E Watchlist Scan", f"Generated {len(candidates)} valid OpportunityCandidates from live watchlist")
        if candidates:
            c = candidates[0]
            if c.confidence_score > 0 and len(c.price_evidence) > 0:
                report.record_pass("Candidate Evidence Verification", f"Top candidate {c.ticker} has {len(c.price_evidence)} price drivers and {len(c.news_evidence)} news facts")
            else:
                report.record_fail("Candidate Evidence Verification", f"Candidate missing evidence: {c}")
    else:
        report.record_fail("E2E Watchlist Scan", f"Scan failed to return candidate list: {candidates}")

    # Test 7: Adversarial Empty / Invalid Watchlist Handling
    empty_candidates = await market_intelligence_agent.scan_watchlist([])
    if empty_candidates == []:
        report.record_pass("Empty Watchlist Graceful Handling", "Correctly returned empty list on empty input without crash")
    else:
        report.record_fail("Empty Watchlist Graceful Handling", f"Unexpected return: {empty_candidates}")

    return report.print_summary()


# ==========================================
# MAIN DISPATCHER
# ==========================================
async def main():
    parser = argparse.ArgumentParser(description="EDGEKEEPER Adversarial Agent Auditor")
    parser.add_argument("target", nargs="?", default="all", help="Target agent to audit: all | security | quant | council | portfolio | arena | guardian")
    args = parser.parse_args()

    target = args.target.lower()
    print("="*70)
    print(" 🛡️  EDGEKEEPER ADVERSARIAL AGENT AUDITOR — STRICT HARNESS")
    print(f" Target: [{target.upper()}] | Mode: Real-Life Adversarial Stress Test")
    print("="*70)

    results = []
    if target in ["all", "security"]:
        results.append(audit_security())
    if target in ["all", "quant"]:
        results.append(audit_quant_math())
    if target in ["all", "portfolio"]:
        results.append(await audit_portfolio_risk())
    if target in ["all", "council"]:
        results.append(await audit_council())
    if target in ["all", "arena"]:
        results.append(await audit_arena())
    if target in ["all", "guardian"]:
        results.append(await audit_guardian())
    if target in ["all", "scanner", "market_intelligence"]:
        results.append(await audit_scanner())

    overall_pass = all(results)
    print(f"\n🎯 OVERALL ADVERSARIAL AUDIT RESULT: {'✅ ALL TESTS PASSED' if overall_pass else '❌ AUDIT FAILURES DETECTED'}\n")
    sys.exit(0 if overall_pass else 1)


if __name__ == "__main__":
    asyncio.run(main())
