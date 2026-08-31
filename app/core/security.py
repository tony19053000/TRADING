import logging
from app.config import settings

logger = logging.getLogger(__name__)


def validate_paper_trading_safety() -> bool:
    """
    Hard security check enforcing that EdgeKeeper only executes against Alpaca Paper API.
    Raises RuntimeError if live production trading URL is detected.
    """
    if not settings.PAPER_TRADING_ONLY:
        raise RuntimeError("CRITICAL SAFETY BLOCK: PAPER_TRADING_ONLY must be set to True.")

    base_url = settings.APCA_API_BASE_URL.lower()
    if "paper-api.alpaca.markets" not in base_url:
        raise RuntimeError(
            f"CRITICAL SAFETY BLOCK: Invalid non-paper Alpaca URL '{settings.APCA_API_BASE_URL}'. "
            "EdgeKeeper is strictly hardcoded to PAPER TRADING ONLY."
        )

    logger.info("Paper trading safety check PASSED. Target endpoint: %s", settings.APCA_API_BASE_URL)
    return True


def check_api_credentials_present() -> dict:
    """Returns status of required server-side secret API keys."""
    return {
        "alpaca_configured": bool(settings.ALPACA_API_KEY and settings.ALPACA_SECRET_KEY),
        "gemini_configured": bool(settings.GEMINI_API_KEY),
        "paper_trading_only": settings.PAPER_TRADING_ONLY,
        "endpoint": settings.APCA_API_BASE_URL,
    }
