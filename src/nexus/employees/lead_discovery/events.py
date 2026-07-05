from __future__ import annotations

from datetime import datetime, timezone
import uuid
from typing import Any

from nexus.employees.lead_discovery.models import LeadDiscoveryRequest
from nexus.kernel.events import Event


class BusinessesDiscoveredEvent(Event):
    """Event published after a discovery run completes."""

    def __init__(
        self,
        search_request: LeadDiscoveryRequest,
        provider: str | None,
        business_count: int,
        business_ids: list[str],
        metadata: dict[str, Any] | None = None,
        event_id: str | None = None,
        event_type: str = "businesses.discovered",
        source: str = "lead_discovery",
        payload: dict[str, Any] | None = None,
        timestamp: datetime | None = None,
    ) -> None:
        super().__init__(
            event_id=event_id or str(uuid.uuid4()),
            event_type=event_type,
            source=source,
            payload=payload or {},
            metadata=metadata or {},
            timestamp=timestamp or datetime.now(timezone.utc),
        )
        self.search_request = search_request
        self.provider = provider
        self.business_count = business_count
        self.business_ids = business_ids
