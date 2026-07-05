from __future__ import annotations

import logging
from typing import Any

from nexus.kernel.event_bus import EventBus
from nexus.kernel.events import Event
from nexus.kernel.interfaces import ManagerProtocol


class NexusKernel:
    """Central coordination layer for the Nexus platform.

    The kernel owns platform startup, manager registration, and in-memory event routing.
    It intentionally does not implement business logic.
    """

    def __init__(self) -> None:
        self.logger = logging.getLogger("nexus.kernel")
        self._event_bus = EventBus()
        self._managers: dict[str, ManagerProtocol] = {}
        self._started = False

    def initialize(self) -> None:
        """Initialize the kernel runtime."""
        self.logger.info("Kernel starting")
        self._started = True
        self.logger.info("Kernel started")

    def start(self) -> None:
        """Start the kernel."""
        if not self._started:
            self.initialize()
        self.logger.info("Kernel ready")

    def shutdown(self) -> None:
        """Shutdown the kernel gracefully."""
        self._started = False
        self.logger.info("Kernel shutting down")

    def register_manager(self, name: str, manager: ManagerProtocol) -> None:
        """Register a manager with the kernel."""
        self._managers[name] = manager
        self.logger.info("Manager registered: %s", name)

    def get_manager(self, name: str) -> ManagerProtocol | None:
        """Return a registered manager by name."""
        return self._managers.get(name)

    def publish(self, event: Event) -> None:
        """Publish an event through the in-memory event bus."""
        self.logger.info("Event published: %s", event.event_type)
        self._event_bus.publish(event)

    def subscribe(self, event_type: str, handler: Any) -> None:
        """Subscribe a handler to an event type."""
        self._event_bus.subscribe(event_type, handler)
        self.logger.info("Event subscription registered: %s", event_type)
