"""In-process async event bus for real-time run updates.

Supports publish/subscribe per run_id so WebSocket connections
only receive events for the run they're monitoring.
"""

import asyncio
import dataclasses
import json
from collections import defaultdict


class EventBus:
    """Simple in-process pub/sub event bus keyed by run_id."""

    def __init__(self) -> None:
        self._subscribers: dict[int, list[asyncio.Queue]] = defaultdict(list)

    def subscribe(self, run_id: int) -> asyncio.Queue:
        """Subscribe to events for a specific run. Returns a Queue to await on."""
        queue: asyncio.Queue = asyncio.Queue()
        self._subscribers[run_id].append(queue)
        return queue

    def unsubscribe(self, run_id: int, queue: asyncio.Queue) -> None:
        """Remove a subscriber queue."""
        if run_id in self._subscribers:
            self._subscribers[run_id] = [
                q for q in self._subscribers[run_id] if q is not queue
            ]
            if not self._subscribers[run_id]:
                del self._subscribers[run_id]

    async def publish(self, run_id: int, event: object) -> None:
        """Publish an event to all subscribers of a run."""
        if run_id not in self._subscribers:
            return
        data = self._serialize(event)
        for queue in self._subscribers[run_id]:
            await queue.put(data)

    def publish_sync(self, run_id: int, event: object) -> None:
        """Publish from synchronous code (puts into queues without awaiting)."""
        if run_id not in self._subscribers:
            return
        data = self._serialize(event)
        for queue in self._subscribers[run_id]:
            queue.put_nowait(data)

    @staticmethod
    def _serialize(event: object) -> str:
        if dataclasses.is_dataclass(event) and not isinstance(event, type):
            return json.dumps(dataclasses.asdict(event))
        return json.dumps({"data": str(event)})


# Singleton event bus instance
event_bus = EventBus()
