from fastapi import APIRouter
from app.config import settings
from app.core.security import check_api_credentials_present

router = APIRouter(prefix="/api/system", tags=["System"])


@router.get("/health")
def get_health():
    """Returns basic system health status."""
    return {
        "status": "ok",
        "app_name": settings.APP_NAME,
        "environment": settings.ENVIRONMENT,
        "paper_trading_only": settings.PAPER_TRADING_ONLY,
    }


@router.get("/config")
def get_config():
    """Returns safe user-facing system configuration parameters."""
    return {
        "app_name": settings.APP_NAME,
        "environment": settings.ENVIRONMENT,
        "paper_trading_only": settings.PAPER_TRADING_ONLY,
        "primary_model": settings.GEMINI_PRIMARY_MODEL,
        "fallback_model": settings.GEMINI_FALLBACK_MODEL,
        "default_max_risk": settings.DEFAULT_USER_MAX_RISK,
        "watchlist": settings.watchlist_symbols,
        "credentials_status": check_api_credentials_present()
    }
