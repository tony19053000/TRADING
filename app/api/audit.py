from typing import List, Dict, Any
from fastapi import APIRouter

from app.services.audit_service import audit_service

router = APIRouter(prefix="/api/audit", tags=["Observability & Audit"])


@router.get("/timeline")
def get_audit_timeline_endpoint(limit: int = 50):
    """Retrieves chronological audit log timeline records across all application agents."""
    return audit_service.get_timeline_logs(limit=limit)
