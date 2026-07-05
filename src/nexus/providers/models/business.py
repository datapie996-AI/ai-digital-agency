from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional


@dataclass(slots=True)
class Location:
    """Generic location model for a business."""

    city: Optional[str] = None
    region: Optional[str] = None
    country: Optional[str] = None
    postal_code: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None


@dataclass(slots=True)
class ContactInformation:
    """Generic contact details for a business."""

    phone: Optional[str] = None
    email: Optional[str] = None
    website: Optional[str] = None


@dataclass(slots=True)
class WebsiteInformation:
    """Generic website metadata for a business."""

    url: Optional[str] = None
    title: Optional[str] = None
    description: Optional[str] = None


@dataclass(slots=True)
class Business:
    """Platform-agnostic business model used by Nexus."""

    business_id: str
    name: str
    category: Optional[str] = None
    location: Optional[Location] = None
    contact: Optional[ContactInformation] = None
    website: Optional[WebsiteInformation] = None
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class BusinessSearchRequest:
    """Generic request used to search for businesses."""

    query: str
    location: Optional[str] = None
    category: Optional[str] = None
    limit: int = 10


@dataclass(slots=True)
class BusinessSearchResult:
    """Generic result returned from a provider search."""

    business_id: str
    name: str
    category: Optional[str] = None
    location: Optional[Location] = None
    metadata: dict[str, Any] = field(default_factory=dict)
