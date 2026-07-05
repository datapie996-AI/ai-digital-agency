from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


@dataclass(slots=True)
class Event:
    """Generic event envelope for Kernel coordination.

    The event payload is intentionally generic so business-specific events can be added later
    without changing the core kernel contract.
    """

    event_id: str
    event_type: str
    source: str
    payload: dict[str, Any] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
