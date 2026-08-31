from datetime import datetime, timezone
from typing import Optional
from sqlmodel import SQLModel, Field


class TradeRecord(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    trade_id: str = Field(index=True, unique=True)
    ticker: str = Field(index=True)
    direction: str
    strategy_type: str
    winning_specialist: str
    status: str = Field(default="OPEN", index=True)  # OPEN, FILLED, CANCELLED, CLOSED
    
    # Alpaca Order details
    alpaca_order_id: Optional[str] = None
    entry_price: Optional[float] = None
    exit_price: Optional[float] = None
    net_pnl: Optional[float] = None
    
    # Digital Twin Metrics
    naive_baseline_pnl: Optional[float] = None
    edge_preserved: Optional[float] = None
    
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class AuditLog(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    trade_id: Optional[str] = Field(default=None, index=True)
    agent_name: str = Field(index=True)
    event_type: str = Field(index=True)
    payload_json: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class LearningMemoryRecord(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    regime_type: str = Field(index=True)
    winning_specialist: str
    edge_preserved: float
    key_lesson: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class TradeOutcomePostMortemRecord(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    symbol: str = Field(index=True)
    strategy_type: str
    regime: str = Field(index=True)
    realized_pnl: float
    predicted_friction: float
    actual_friction: float
    lessons_learned: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

