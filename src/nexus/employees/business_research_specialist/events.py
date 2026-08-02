from __future__ import annotations

from datetime import datetime, timezone
import uuid
from typing import Any, Optional

from nexus.employees.business_research_specialist.models import BusinessResearchRequest, BusinessResearchResult
from nexus.kernel.events import Event


class BusinessResearchedEvent(Event):
    """Event published after a business research completes."""

    def __init__(
        self,
        request: BusinessResearchRequest,
        business_id: str,
        metadata: dict[str, Any] | None = None,
        event_id: str | None = None,
        event_type: str = "business.researched",
        source: str = "business_research_specialist",
        payload: dict[str, Any] | None = None,
        timestamp: datetime | None = None,
    ) -> None:
        super().__init__(
            event_id=event_id or str(uuid.uuid4()),
            event_type=event_type,
            source=source,
            payload=payload,
            timestamp=timestamp or datetime.now(timezone.utc),
        )
        # Store request and result data in payload for event subscribers
        if payload is None:
            payload = {}
        payload.update({
            "request": request.model_dump() if hasattr(request, 'model_dump') else request.dict(),
            "business_id": business_id,
            "metadata": metadata or {}
        })