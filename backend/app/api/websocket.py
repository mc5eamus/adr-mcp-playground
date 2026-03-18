"""WebSocket endpoint for live run monitoring.

Clients connect to /ws/runs/{run_id} and receive JSON events
as the run progresses (step_started, step_completed, well_updated,
run_status, error).
"""

import asyncio
import json

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.events.event_bus import event_bus

router = APIRouter()


@router.websocket("/ws/runs/{run_id}")
async def run_websocket(websocket: WebSocket, run_id: int):
    """WebSocket endpoint streaming run events to the client."""
    await websocket.accept()
    queue = event_bus.subscribe(run_id)

    try:
        while True:
            # Wait for the next event
            data = await queue.get()
            await websocket.send_text(data)
    except WebSocketDisconnect:
        pass
    except asyncio.CancelledError:
        pass
    finally:
        event_bus.unsubscribe(run_id, queue)
