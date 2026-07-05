from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional


@dataclass(slots=True)
class LeadDiscoveryRequest:
    """Input request for discovering businesses."""

    country: str
    region: Optional[str] = None
    city: Optional[str] = None
    business_category: Optional[str] = None
    search_radius_km: Optional[int] = None
    max_results: int = 100


@dataclass(slots=True)
class NormalizedBusiness:
    """Normalized business representation returned by the employee."""

    business_id: str
    business_name: str
    business_category: Optional[str] = None
    address: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    phone: Optional[str] = None
    website: Optional[str] = None
    provider: Optional[str] = None
    provider_business_id: Optional[str] = None
    email: Optional[str] = None
    opening_hours: Optional[str] = None
    google_rating: Optional[float] = None
    review_count: Optional[int] = None
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class LeadDiscoveryResult:
    """Result returned after the lead discovery workflow completes."""

    businesses: list[NormalizedBusiness]
    business_count: int
    provider_used: Optional[str] = None
    execution_time_ms: Optional[int] = None
    search_metadata: dict[str, Any] = field(default_factory=dict)
