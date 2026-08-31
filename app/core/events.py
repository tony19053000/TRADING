import asyncio
import json
import logging
from datetime import datetime, timezone
from typing import AsyncGenerator, List, Dict, Any

logger = logging.getLogger(__name__)


class EventBus:
    """
    In-memory Server-Sent Events (SSE) Event Bus.
    Allows LangGraph agents and system components to broadcast live activity
    to connected UI clients.
    """

    def __init__(self):
        self._subscribers: List[asyncio.Queue] = []

    def subscribe(self) -> asyncio.Queue:
        queue = asyncio.Queue()
        self._subscribers.append(queue)
        logger.debug("New SSE subscriber added. Total subscribers: %d", len(self._subscribers))
        return queue

    def unsubscribe(self, queue: asyncio.Queue):
        if queue in self._subscribers:
            self._subscribers.remove(queue)
            logger.debug("SSE subscriber removed. Remaining subscribers: %d", len(self._subscribers))

    async def publish(self, event_type: str, data: Dict[str, Any], agent_name: str = "System"):
        """Broadcast an event payload to all active SSE subscribers."""
        payload = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "event_type": event_type,
            "agent_name": agent_name,
            "data": data
        }
        json_data = json.dumps(payload)
        
        # Publish to all connected queues
        for queue in list(self._subscribers):
            try:
                queue.put_nowait(json_data)
            except Exception as e:
                logger.warning("Failed to queue event for subscriber: %s", e)

    async def event_generator(self, queue: asyncio.Queue) -> AsyncGenerator[str, None]:
        """Async generator yielding SSE formatted strings for FastAPI responses."""
        try:
            while True:
                data = await queue.get()
                yield f"data: {data}\n\n"
        except asyncio.CancelledError:
            self.unsubscribe(queue)


# Singleton event bus instance
event_bus = EventBus()
