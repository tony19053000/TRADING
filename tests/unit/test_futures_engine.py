import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.futures.scenario_generator import generate_market_futures
from app.futures.option_repricer import reprice_spread_along_paths
from app.futures.evaluator import evaluate_simulation_results
from app.models.domain import SimulationSummary

client = TestClient(app)


def test_scenario_generator():
    data = generate_market_futures(spot=100.0, num_scenarios=1000, seed=42)
    assert data["num_scenarios"] == 1000
    assert len(data["terminal_prices"]) == 1000
    assert len(data["spread_multipliers"]) == 1000
    assert data["mean_price"] > 0
    assert data["min_price"] <= data["mean_price"] <= data["max_price"]


def test_option_repricer():
    fut = generate_market_futures(spot=100.0, num_scenarios=100, seed=42)
    repriced = reprice_spread_along_paths(
        initial_spot=100.0,
        initial_spread_value=2.50,
        delta=0.25,
        gamma=0.03,
        terminal_prices=fut["terminal_prices"],
        spread_multipliers=fut["spread_multipliers"]
    )
    assert len(repriced) == 100
    assert repriced[0]["simulated_spread_value"] > 0


def test_simulation_evaluator():
    fut = generate_market_futures(spot=100.0, num_scenarios=100, seed=42)
    repriced = reprice_spread_along_paths(
        initial_spot=100.0,
        initial_spread_value=2.50,
        delta=0.25,
        gamma=0.03,
        terminal_prices=fut["terminal_prices"],
        spread_multipliers=fut["spread_multipliers"]
    )
    summary = evaluate_simulation_results(repriced, initial_limit_price=2.50)
    assert isinstance(summary, SimulationSummary)
    assert 0.0 <= summary.fill_rate_percent <= 100.0
    assert summary.robustness_score > 0.0


def test_futures_api_endpoint():
    payload = {
        "spot": 125.50,
        "initial_spread_value": 2.50,
        "delta": 0.25,
        "gamma": 0.03,
        "volatility": 0.25,
        "regime": "TRENDING_UP",
        "num_scenarios": 1000
    }
    response = client.post("/api/futures/simulate", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["total_scenarios"] == 1000
    assert "fill_rate_percent" in data
    assert "robustness_score" in data
