from __future__ import annotations

from collections import defaultdict
from typing import Any, Callable

from nexus.kernel.events import Event


class EventBus:
    """In-memory event bus used for lightweight event routing within Nexus."""

    def __init__(self) -> None:
        self._subscribers: dict[str, list[Callable[[Event], None]]] = defaultdict(list)

    def publish(self, event: Event) -> None:
        """Publish an event to every subscribed handler for its event type."""
        for callback in list(self._subscribers.get(event.event_type, [])):
            callback(event)

    def subscribe(self, event_type: str, callback: Callable[[Event], None]) -> None:
        """Register a handler for an event type."""
        self._subscribers[event_type].append(callback)

    def unsubscribe(self, event_type: str, callback: Callable[[Event], None]) -> None:
        """Remove a handler from the subscription list for an event type."""
        if event_type in self._subscribers:
            self._subscribers[event_type] = [
                existing for existing in self._subscribers[event_type] if existing is not callback
            ]
