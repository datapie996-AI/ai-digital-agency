from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Optional


class BusinessStatus(str, Enum):
    """Lifecycle status for a business record in the shared repository."""

    DISCOVERED = "DISCOVERED"
    RESEARCHED = "RESEARCHED"
    QUALIFIED = "QUALIFIED"
    CONTACTED = "CONTACTED"
    CLOSED = "CLOSED"
    ARCHIVED = "ARCHIVED"


@dataclass(slots=True)
class Business:
    """Persistent business entity stored in the shared Nexus repository."""

    business_id: str
    business_name: str
    business_category: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    website: Optional[str] = None
    email: Optional[str] = None
    provider: Optional[str] = None
    provider_business_id: Optional[str] = None
    status: BusinessStatus = BusinessStatus.DISCOVERED
    metadata: dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
