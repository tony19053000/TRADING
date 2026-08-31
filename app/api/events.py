from fastapi import APIRouter
from sse_starlette.sse import EventSourceResponse
from app.core.events import event_bus

router = APIRouter(prefix="/api/events", tags=["Events"])


@router.get("/stream")
async def stream_events():
    """SSE endpoint streaming live agent activities to connected UI clients."""
    queue = event_bus.subscribe()
    return EventSourceResponse(event_bus.event_generator(queue))
