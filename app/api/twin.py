from fastapi import APIRouter
from pydantic import BaseModel

from app.models.domain import OptionSpread, ExecutionProposal, DigitalTwinComparison
from app.twin.counterfactual_engine import run_counterfactual_benchmark

router = APIRouter(prefix="/api/twin", tags=["Digital Twin Benchmark"])


class BenchmarkRequest(BaseModel):
    spread: OptionSpread
    execution_plan: ExecutionProposal


@router.post("/benchmark", response_model=DigitalTwinComparison)
def run_digital_twin_benchmark_endpoint(req: BenchmarkRequest):
    """Compares EdgeKeeper execution strategy against Naive Market Order baseline."""
    return run_counterfactual_benchmark(req.spread, req.execution_plan)
