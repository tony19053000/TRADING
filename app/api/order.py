from fastapi import APIRouter
from pydantic import BaseModel

from app.models.domain import OptionSpread, ExecutionProposal
from app.services.order_execution_service import order_execution_service

router = APIRouter(prefix="/api/orders", tags=["Paper Orders"])


class SubmitOrderRequest(BaseModel):
    spread: OptionSpread
    execution_plan: ExecutionProposal
    contracts_count: int = 1


class RepriceOrderRequest(BaseModel):
    new_limit_price: float


@router.post("/submit")
def submit_paper_order_endpoint(req: SubmitOrderRequest):
    """Submits winning options execution plan to Alpaca PAPER Trading."""
    return order_execution_service.submit_paper_options_order(
        spread=req.spread,
        execution_plan=req.execution_plan,
        contracts_count=req.contracts_count
    )


@router.get("/{order_id}")
def get_order_status_endpoint(order_id: str):
    """Retrieves status of active paper order."""
    return order_execution_service.get_order_status(order_id)


@router.post("/{order_id}/cancel")
def cancel_order_endpoint(order_id: str):
    """Cancels a pending paper order."""
    return order_execution_service.cancel_order(order_id)


@router.post("/{order_id}/reprice")
def reprice_order_endpoint(order_id: str, req: RepriceOrderRequest):
    """Reprices limit price of a pending paper order."""
    return order_execution_service.reprice_order(order_id, req.new_limit_price)
