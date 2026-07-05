from __future__ import annotations

import logging
import time
import uuid
from typing import Any, Optional

from nexus.employees.lead_discovery.events import BusinessesDiscoveredEvent
from nexus.employees.lead_discovery.models import LeadDiscoveryRequest, LeadDiscoveryResult, NormalizedBusiness
from nexus.kernel.events import Event
from nexus.kernel.kernel import NexusKernel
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

    def discover(self, request: LeadDiscoveryRequest) -> LeadDiscoveryResult:
        """Discover businesses using the selected provider and normalize the results."""
        started_at = time.perf_counter()
        self.logger.info("Request started")

        provider_name = self._select_provider_name(request)
        if provider_name is None:
            self.logger.warning("No provider available")
            return LeadDiscoveryResult(businesses=[], business_count=0, provider_used=None)

        self.logger.info("Provider selected: %s", provider_name)
        provider = self.provider_manager.get_provider(provider_name)
        if provider is None:
            self.logger.warning("Selected provider unavailable")
            return LeadDiscoveryResult(businesses=[], business_count=0, provider_used=provider_name)

        search_request = BusinessSearchRequest(
            query=request.business_category or "",
            location=request.city or request.region or request.country,
            category=request.business_category,
            limit=request.max_results,
        )

        try:
            raw_results = provider.search_businesses(search_request)
        except Exception as exc:  # noqa: BLE001
            self.logger.exception("Provider error: %s", exc)
            return LeadDiscoveryResult(businesses=[], business_count=0, provider_used=provider_name)

        self.logger.info("Businesses retrieved: %d", len(raw_results))
        normalized = [self._normalize_business(result, provider_name) for result in raw_results]
        self.logger.info("Businesses normalized: %d", len(normalized))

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
        self.kernel.publish(event)
        self.logger.info("Event published")

        execution_time_ms = int((time.perf_counter() - started_at) * 1000)
        self.logger.info("Request completed")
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
