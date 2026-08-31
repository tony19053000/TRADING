import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_full_e2e_api_workflow_demo():
    # 1. Check System Health & Paper Trading Security
    health_resp = client.get("/api/system/health")
    assert health_resp.status_code == 200
    assert health_resp.json()["paper_trading_only"] is True

    # 2. Trigger Market Intelligence Scanner
    scan_resp = client.post("/api/scanner/scan", json={"watchlist": ["NVDA", "AAPL"]})
    assert scan_resp.status_code == 200
    candidates = scan_resp.json()
    assert isinstance(candidates, list)
    assert len(candidates) > 0

    top_candidate = candidates[0]

    # 3. Trigger Opportunity Council Debate
    council_resp = client.post("/api/council/evaluate", json=top_candidate)
    assert council_resp.status_code == 200
    debate = council_resp.json()
    assert "judge_decision" in debate

    # 4. Trigger Options Strategist
    strategist_resp = client.post("/api/strategist/build-strategy", json={
        "symbol": top_candidate["ticker"],
        "direction": top_candidate["direction"]
    })
    assert strategist_resp.status_code == 200
    spread = strategist_resp.json()
    assert "strategy_type" in spread

    # 5. Trigger Portfolio & Risk Audit
    portfolio_resp = client.post("/api/portfolio/audit-risk", json={
        "spread": spread,
        "user_max_risk": 500.0
    })
    assert portfolio_resp.status_code == 200
    audit = portfolio_resp.json()
    assert "is_approved" in audit

    # 6. Trigger Futures Engine Scenario Simulation
    futures_resp = client.post("/api/futures/simulate", json={
        "spot": 125.50,
        "initial_spread_value": spread["net_debit"],
        "delta": 0.25,
        "gamma": 0.03,
        "num_scenarios": 100
    })
    assert futures_resp.status_code == 200
    assert futures_resp.json()["total_scenarios"] == 100

    # 7. Trigger Execution Arena Competition
    arena_resp = client.post("/api/arena/run-competition", json={
        "spread": spread,
        "spot_price": 125.50,
        "num_scenarios": 100
    })
    assert arena_resp.status_code == 200
    arena_data = arena_resp.json()
    winning_plan = arena_data["winning_proposal"]

    # 8. Submit Paper Options Order
    order_resp = client.post("/api/orders/submit", json={
        "spread": spread,
        "execution_plan": winning_plan,
        "contracts_count": audit.get("recommended_contracts", 1)
    })
    assert order_resp.status_code == 200
    order_info = order_resp.json()
    assert order_info["is_paper"] is True

    # 9. Trigger Guardian Agent Check
    guardian_resp = client.post("/api/guardian/monitor", json={
        "order_id": order_info["order_id"],
        "symbol": top_candidate["ticker"],
        "current_limit_price": winning_plan["initial_limit_price"],
        "max_acceptable_price": winning_plan["max_acceptable_price"]
    })
    assert guardian_resp.status_code == 200
    assert "action" in guardian_resp.json()

    # 10. Trigger Digital Twin Counterfactual Benchmark
    twin_resp = client.post("/api/twin/benchmark", json={
        "spread": spread,
        "execution_plan": winning_plan
    })
    assert twin_resp.status_code == 200
    twin_data = twin_resp.json()
    assert twin_data["edge_preserved_dollars"] >= 0.0

    # 11. Trigger Evaluator Agent Post-Mortem
    eval_resp = client.post("/api/evaluator/post-mortem", json={
        "spread": spread,
        "execution_plan": winning_plan,
        "actual_fill_price": winning_plan["initial_limit_price"],
        "realized_pnl": 120.0
    })
    assert eval_resp.status_code == 200
    assert "post_mortem" in eval_resp.json()

    # 12. Check Chronological Audit Timeline Logs
    audit_resp = client.get("/api/audit/timeline?limit=10")
    assert audit_resp.status_code == 200
    assert isinstance(audit_resp.json(), list)
