import logging
import json
from typing import Dict, Any, List, Optional
from sqlmodel import Session, select

from app.core.database import engine, init_db
from app.models.database_models import AuditLog

logger = logging.getLogger(__name__)


class AuditService:
    """
    Centralized Audit Service.
    Persists structured audit events across all 8 Primary Agents into SQLite database.
    """

    def record_event(
        self,
        agent_name: str,
        event_type: str,
        payload: Dict[str, Any],
        trade_id: Optional[str] = None
    ) -> AuditLog:
        init_db()
        with Session(engine) as session:
            log_record = AuditLog(
                agent_name=agent_name,
                event_type=event_type,
                trade_id=trade_id,
                payload_json=json.dumps(payload, default=str)
            )
            session.add(log_record)
            session.commit()
            session.refresh(log_record)
            logger.info("Audit log recorded ID %d [%s - %s]", log_record.id, agent_name, event_type)
            return log_record

    def get_timeline_logs(self, limit: int = 50) -> List[Dict[str, Any]]:
        init_db()
        with Session(engine) as session:
            statement = select(AuditLog).order_by(AuditLog.id.desc()).limit(limit)
            records = session.exec(statement).all()
            results = []
            for r in records:
                try:
                    p = json.loads(r.payload_json)
                except Exception:
                    p = {}
                results.append({
                    "id": r.id,
                    "trade_id": r.trade_id,
                    "agent_name": r.agent_name,
                    "event_type": r.event_type,
                    "payload": p,
                    "timestamp": r.timestamp.isoformat()
                })
            return results


audit_service = AuditService()
