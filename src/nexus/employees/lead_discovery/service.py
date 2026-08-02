from __future__ import annotations

import logging
import time
import uuid
from typing import Any, Optional

from nexus.employees.lead_discovery.events import BusinessesDiscoveredEvent
from nexus.employees.lead_discovery.models import LeadDiscoveryRequest, LeadDiscoveryResult, NormalizedBusiness
from nexus.kernel.events import Event
from nexus.kernel.kernel import NexusKernel
from nexus.memory.business_repository import BusinessRepository
from nexus.memory.models import Business, BusinessStatus
from nexus.providers.models.business import BusinessSearchRequest, BusinessSearchResult
from nexus.providers.services.provider_manager import ProviderManager


class LeadDiscoveryService:
    """Service layer for lead discovery orchestration.

    This layer stays provider-agnostic and only translates between the employee contract and
    the provider framework.
    """

    def __init__(self, provider_manager: ProviderManager, kernel: NexusKernel) -> None:
        self.provider_manager = provider_manager
        self.kernel = kernel
        self.logger = logging.getLogger("nexus.employees.lead_discovery")
        self.repository = BusinessRepository()

    def discover(self, request: LeadDiscoveryRequest) -> LeadDiscoveryResult:
        """Discover businesses using the selected provider and normalize the results."""
        started_at = time.perf_counter()
        self.logger.info("Request started")
        self.logger.debug("Discover request received: %s", request)

        provider_name = self._select_provider_name(request)
        self.logger.debug("Provider selection result: %s", provider_name)
        if provider_name is None:
            self.logger.warning("No provider available")
            return LeadDiscoveryResult(businesses=[], business_count=0, provider_used=None)

        self.logger.info("Provider selected: %s", provider_name)
        self.logger.debug("Selected provider: %s", provider_name)
        provider = self.provider_manager.get_provider(provider_name)
        self.logger.debug("Provider instance retrieved: %s", provider)
        if provider is None:
            self.logger.warning("Selected provider unavailable")
            return LeadDiscoveryResult(businesses=[], business_count=0, provider_used=provider_name)

        self.logger.debug("Creating search request")
        search_request = BusinessSearchRequest(
            query=request.business_category or "",
            location=request.city or request.region or request.country,
            category=request.business_category,
            limit=request.max_results,
        )
        self.logger.debug("Search request created: %s", search_request)

        try:
            self.logger.debug("Calling provider.search_businesses")
            raw_results = provider.search_businesses(search_request)
            self.logger.debug("Provider search completed, raw results: %d", len(raw_results))
        except Exception as exc:  # noqa: BLE001
            self.logger.exception("Provider error: %s", exc)
            return LeadDiscoveryResult(businesses=[], business_count=0, provider_used=provider_name)

        self.logger.info("Businesses retrieved: %d", len(raw_results))
        self.logger.debug("Raw results: %s", raw_results)
        
        self.logger.debug("Normalizing businesses")
        normalized = [self._normalize_business(result, provider_name) for result in raw_results]
        self.logger.debug("Businesses normalized: %d", len(normalized))
        self.logger.debug("Normalized businesses: %s", normalized)

        persisted_businesses = [self._persist_business(business, provider_name) for business in normalized]
        self.logger.info("Persisted %d businesses to the repository", len(persisted_businesses))

        event = BusinessesDiscoveredEvent(
            event_id=str(uuid.uuid4()),
            event_type="businesses.discovered",
            source="lead_discovery",
            search_request=request,
            provider=provider_name,
            business_count=len(normalized),
            business_ids=[business.business_id for business in normalized],
            payload={
                "request": request,
                "provider": provider_name,
                "business_count": len(normalized),
            },
        )
        self.logger.debug("Publishing event: %s", event.event_id)
        self.kernel.publish(event)
        self.logger.info("Event published")
        self.logger.debug("Event published successfully")

        execution_time_ms = int((time.perf_counter() - started_at) * 1000)
        self.logger.info("Request completed in %d ms", execution_time_ms)
        self.logger.debug("Returning result: %d businesses", len(normalized))
        return LeadDiscoveryResult(
            businesses=normalized,
            business_count=len(normalized),
            provider_used=provider_name,
            execution_time_ms=execution_time_ms,
            search_metadata={
                "country": request.country,
                "region": request.region,
                "city": request.city,
                "business_category": request.business_category,
                "search_radius_km": request.search_radius_km,
                "max_results": request.max_results,
                "repository_path": str(self.repository.db_path),
                "persisted_businesses": [business.business_id for business in persisted_businesses],
            },
        )

    def _select_provider_name(self, request: LeadDiscoveryRequest) -> Optional[str]:
        """Select a provider. The default is the first registered provider."""
        provider_names = self.provider_manager.list_providers()
        return provider_names[0] if provider_names else None

    def _normalize_business(self, business: BusinessSearchResult, provider_name: str) -> NormalizedBusiness:
        """Normalize provider-specific search results into the Nexus business model."""
        metadata = business.metadata or {}
        return NormalizedBusiness(
            business_id=business.business_id,
            business_name=business.name,
            business_category=business.category,
            address=metadata.get("address"),
            latitude=metadata.get("latitude"),
            longitude=metadata.get("longitude"),
            phone=metadata.get("phone"),
            website=metadata.get("website"),
            provider=provider_name,
            provider_business_id=business.business_id,
            email=metadata.get("email"),
            opening_hours=metadata.get("opening_hours"),
            google_rating=metadata.get("google_rating"),
            review_count=metadata.get("review_count"),
            metadata=metadata,
        )

    def _persist_business(self, normalized_business: NormalizedBusiness, provider_name: str) -> Business:
        """Save a discovered business into the shared repository."""
        business = Business(
            business_id=normalized_business.business_id,
            business_name=normalized_business.business_name,
            business_category=normalized_business.business_category,
            address=normalized_business.address,
            phone=normalized_business.phone,
            website=normalized_business.website,
            email=normalized_business.email,
            provider=provider_name,
            provider_business_id=normalized_business.provider_business_id,
            status=BusinessStatus.DISCOVERED,
            metadata={
                **(normalized_business.metadata or {}),
                "latitude": normalized_business.latitude,
                "longitude": normalized_business.longitude,
                "opening_hours": normalized_business.opening_hours,
                "google_rating": normalized_business.google_rating,
                "review_count": normalized_business.review_count,
            },
        )
        return self.repository.upsert(business)
