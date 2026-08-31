from fastapi import APIRouter
from pydantic import BaseModel

from app.futures.scenario_generator import generate_market_futures
from app.futures.option_repricer import reprice_spread_along_paths
from app.futures.evaluator import evaluate_simulation_results
from app.models.domain import SimulationSummary

router = APIRouter(prefix="/api/futures", tags=["Futures Simulation Engine"])


class SimulationRequest(BaseModel):
    spot: float = 125.50
    initial_spread_value: float = 2.50
    delta: float = 0.25
    gamma: float = 0.03
    volatility: float = 0.25
    regime: str = "TRENDING_UP"
    num_scenarios: int = 1000


@router.post("/simulate", response_model=SimulationSummary)
def run_simulation_endpoint(req: SimulationRequest):
    """Generates 1,000 market scenarios and evaluates option spread behavior."""
    futures_data = generate_market_futures(
        spot=req.spot,
        volatility=req.volatility,
        regime=req.regime,
        num_scenarios=req.num_scenarios
    )

    repriced = reprice_spread_along_paths(
        initial_spot=req.spot,
        initial_spread_value=req.initial_spread_value,
        delta=req.delta,
        gamma=req.gamma,
        terminal_prices=futures_data["terminal_prices"],
        spread_multipliers=futures_data["spread_multipliers"]
    )

    summary = evaluate_simulation_results(
        repriced_scenarios=repriced,
        initial_limit_price=req.initial_spread_value
    )
    return summary
