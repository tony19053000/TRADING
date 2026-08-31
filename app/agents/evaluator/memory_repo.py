import logging
from typing import List, Dict, Any
from sqlmodel import Session, select

from app.core.database import engine
from app.models.database_models import TradeOutcomePostMortemRecord

logger = logging.getLogger(__name__)


class MemoryRepository:
    """
    SQLite Learning Memory Repository.
    Persists trade post-mortems and retrieves historical lessons to inform future agent decisions.
    """

    def store_post_mortem(
        self,
        symbol: str,
        strategy_type: str,
        regime: str,
        realized_pnl: float,
        predicted_friction: float,
        actual_friction: float,
        lessons: List[str]
    ) -> TradeOutcomePostMortemRecord:
        from app.core.database import init_db
        init_db()

        with Session(engine) as session:

            record = TradeOutcomePostMortemRecord(
                symbol=symbol,
                strategy_type=strategy_type,
                regime=regime,
                realized_pnl=realized_pnl,
                predicted_friction=predicted_friction,
                actual_friction=actual_friction,
                lessons_learned="; ".join(lessons)
            )
            session.add(record)
            session.commit()
            session.refresh(record)
            logger.info("Stored post-mortem record ID %d for %s", record.id, symbol)
            return record

    def get_lessons_by_symbol(self, symbol: str) -> List[str]:
        with Session(engine) as session:
            statement = select(TradeOutcomePostMortemRecord).where(
                TradeOutcomePostMortemRecord.symbol == symbol
            )
            results = session.exec(statement).all()
            lessons = []
            for r in results:
                if r.lessons_learned:
                    lessons.extend(r.lessons_learned.split("; "))
            return lessons

    def get_all_records(self) -> List[Dict[str, Any]]:
        with Session(engine) as session:
            statement = select(TradeOutcomePostMortemRecord)
            records = session.exec(statement).all()
            return [
                {
                    "id": r.id,
                    "symbol": r.symbol,
                    "strategy_type": r.strategy_type,
                    "regime": r.regime,
                    "realized_pnl": r.realized_pnl,
                    "predicted_friction": r.predicted_friction,
                    "actual_friction": r.actual_friction,
                    "lessons_learned": r.lessons_learned,
                    "created_at": r.created_at.isoformat()
                }
                for r in records
            ]


memory_repo = MemoryRepository()
