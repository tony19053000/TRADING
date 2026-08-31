import os
from typing import List
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    # Core Application Settings
    APP_NAME: str = "EdgeKeeper"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    PAPER_TRADING_ONLY: bool = True

    # Broker API Configuration (Alpaca Paper Trading)
    APCA_API_BASE_URL: str = Field(
        default="https://paper-api.alpaca.markets",
        description="Must point strictly to Alpaca paper API endpoint"
    )
    ALPACA_API_KEY: str = Field(default="", description="Alpaca Paper API Key")
    ALPACA_SECRET_KEY: str = Field(default="", description="Alpaca Paper Secret Key")

    # LLM Provider Configuration (Google Gemini Free Tier)
    GEMINI_API_KEY: str = Field(default="", description="Google Gemini API Key")
    GEMINI_PRIMARY_MODEL: str = Field(default="gemini-3.6-flash", description="Primary agent model")
    GEMINI_FALLBACK_MODEL: str = Field(default="gemini-3.5-flash-lite", description="Fallback agent model")

    # Storage & Persistence
    DATABASE_URL: str = Field(default="sqlite:///./edgekeeper.db", description="SQLModel Database URL")

    # Default User Risk & Watchlist Configuration
    DEFAULT_USER_MAX_RISK: float = 500.00
    DEFAULT_WATCHLIST: str = "SPY,QQQ,AAPL,MSFT,NVDA,TSLA"

    @property
    def watchlist_symbols(self) -> List[str]:
        return [s.strip().upper() for s in self.DEFAULT_WATCHLIST.split(",") if s.strip()]


settings = Settings()
