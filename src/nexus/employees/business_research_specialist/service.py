from __future__ import annotations

import logging
import time
import uuid
from typing import Any, Optional

from nexus.employees.business_research_specialist.events import BusinessResearchedEvent
from nexus.employees.business_research_specialist.models import BusinessResearchRequest, BusinessResearchResult
from nexus.employees.lead_discovery.models import NormalizedBusiness
from nexus.kernel.events import Event
from nexus.kernel.kernel import NexusKernel
from nexus.providers.models.business import BusinessSearchRequest
from nexus.providers.services.provider_manager import ProviderManager


class BusinessResearchService:
    """Service layer for business research orchestration."""

    def __init__(self, provider_manager: ProviderManager, kernel: NexusKernel) -> None:
        self.provider_manager = provider_manager
        self.kernel = kernel
        self.logger = logging.getLogger("nexus.employees.business_research_specialist")

    def research(self, request: BusinessResearchRequest) -> BusinessResearchResult:
        """Research a business using the selected provider and normalize the results."""
        started_at = time.perf_counter()
        self.logger.info("Request started")
        self.logger.debug("Research request received: %s", request)

        try:
            business = self._coerce_business(request.business)
            provider_name = self._select_provider_name(business)
            if provider_name is None:
                self.logger.warning("No provider available")
                return self._build_result(
                    business=business,
                    website=None,
                    email=None,
                    phone=None,
                    instagram_url=None,
                    facebook_url=None,
                    linkedin_url=None,
                    google_maps_url=None,
                    opportunity_score=0,
                    summary="No provider available for research.",
                    status="partial",
                    metadata={"explanation": "No provider registered for business research."},
                )

            self.logger.info("Provider selected: %s", provider_name)
            provider = self.provider_manager.get_provider(provider_name)
            if provider is None:
                self.logger.warning("Selected provider unavailable")
                return self._build_result(
                    business=business,
                    website=None,
                    email=None,
                    phone=None,
                    instagram_url=None,
                    facebook_url=None,
                    linkedin_url=None,
                    google_maps_url=None,
                    opportunity_score=0,
                    summary="Selected provider unavailable.",
                    status="partial",
                    metadata={"explanation": f"Provider {provider_name} is not registered."},
                )

            self.logger.info("Step 1: Searching business name via provider")
            search_request = self._build_search_request(business)
            try:
                search_results = provider.search_businesses(search_request)
                self.logger.info("Search completed, found %d results", len(search_results))
            except Exception as exc:  # noqa: BLE001
                self.logger.error("Search failed: %s", exc)
                return self._build_result(
                    business=business,
                    website=None,
                    email=None,
                    phone=None,
                    instagram_url=None,
                    facebook_url=None,
                    linkedin_url=None,
                    google_maps_url=None,
                    opportunity_score=0,
                    summary=f"Search failed: {exc}",
                    status="partial",
                    metadata={"explanation": f"Provider search raised an error: {exc}"},
                )

            if not search_results:
                self.logger.warning("No search results found")
                return self._build_result(
                    business=business,
                    website=None,
                    email=None,
                    phone=None,
                    instagram_url=None,
                    facebook_url=None,
                    linkedin_url=None,
                    google_maps_url=None,
                    opportunity_score=0,
                    summary="No businesses found matching the search criteria.",
                    status="partial",
                    metadata={"explanation": "The provider returned no matching businesses."},
                )

            self.logger.info("Step 2: Selecting best matching business")
            target_business = self._select_business_result(business, search_results)
            if not target_business:
                self.logger.warning("No suitable business match found")
                return self._build_result(
                    business=business,
                    website=None,
                    email=None,
                    phone=None,
                    instagram_url=None,
                    facebook_url=None,
                    linkedin_url=None,
                    google_maps_url=None,
                    opportunity_score=0,
                    summary="No suitable business match found.",
                    status="partial",
                    metadata={"explanation": "The provider returned matches, but none were a strong enough fit."},
                )

            self.logger.info("Step 3: Attempting to get detailed business information")
            detailed_business = target_business
            business_id = self._business_id(target_business)
            if business_id and hasattr(provider, "get_business"):
                try:
                    detailed_business = provider.get_business(business_id) or target_business
                    if detailed_business is not target_business:
                        self.logger.info("Retrieved detailed business by ID")
                except Exception as exc:  # noqa: BLE001
                    self.logger.warning("Failed to get business by ID: %s", exc)
                    detailed_business = target_business

            website = self._extract_website(detailed_business)
            email = self._extract_email(detailed_business)
            phone = self._extract_phone(detailed_business)
            facebook_url = self._extract_social_url(detailed_business, "facebook")
            instagram_url = self._extract_social_url(detailed_business, "instagram")
            linkedin_url = self._extract_social_url(detailed_business, "linkedin")
            google_maps_url = self._extract_google_maps_url(detailed_business)

            opportunity_score = self._calculate_opportunity_score(detailed_business)
            summary = self._generate_research_summary(detailed_business, website, email, phone)
            status = "complete" if any([website, email, phone]) else "partial"
            metadata = {
                "provider": provider_name,
                "search_query": search_request.query,
                "explanation": "Research completed using the selected provider.",
            }

            result = self._build_result(
                business=business,
                website=website,
                email=email,
                phone=phone,
                instagram_url=instagram_url,
                facebook_url=facebook_url,
                linkedin_url=linkedin_url,
                google_maps_url=google_maps_url,
                opportunity_score=opportunity_score,
                summary=summary,
                status=status,
                metadata=metadata,
            )

            self._publish_researched_event(request, provider_name, result)

            execution_time_ms = int((time.perf_counter() - started_at) * 1000)
            self.logger.info("Research completed in %d ms", execution_time_ms)
            return result
        except Exception as exc:  # noqa: BLE001
            self.logger.exception("Business research failed unexpectedly")
            return self._build_result(
                business=self._coerce_business(request.business),
                website=None,
                email=None,
                phone=None,
                instagram_url=None,
                facebook_url=None,
                linkedin_url=None,
                google_maps_url=None,
                opportunity_score=0,
                summary="Research failed unexpectedly.",
                status="partial",
                metadata={"explanation": f"Research failed: {exc}"},
            )

    def _coerce_business(self, business: Any) -> Any:
        """Normalize business-like inputs to the shape expected by this service."""
        return business

    def _business_id(self, business: Any) -> Optional[str]:
        """Extract a stable external identifier from a business-like object."""
        return getattr(business, "business_id", None) or getattr(business, "id", None)

    def _business_name(self, business: Any) -> str:
        """Extract a business name from different business representations."""
        return getattr(business, "business_name", None) or getattr(business, "name", None) or ""

    def _business_category(self, business: Any) -> Optional[str]:
        """Extract a business category from different business representations."""
        return getattr(business, "business_category", None) or getattr(business, "category", None)

    def _business_address(self, business: Any) -> Optional[str]:
        """Extract address-like data from different business representations."""
        address = getattr(business, "address", None)
        if address:
            return str(address)
        location = getattr(business, "location", None)
        if location is None:
            return None
        parts = [getattr(location, "city", None), getattr(location, "region", None), getattr(location, "country", None)]
        return ", ".join(part for part in parts if part)

    def _select_provider_name(self, business: Any) -> Optional[str]:
        """Select the appropriate provider for business research."""
        self.logger.debug("Selecting provider for business: %s", self._business_name(business))
        try:
            providers = self.provider_manager.list_providers()
        except Exception as exc:  # noqa: BLE001
            self.logger.error("Failed to get providers: %s", exc)
            return None

        for provider_name in providers:
            provider = self.provider_manager.get_provider(provider_name)
            if provider is not None and hasattr(provider, "search_businesses"):
                self.logger.debug("Selected provider: %s", provider_name)
                return provider_name

        self.logger.warning("No providers available")
        return None

    def _build_search_request(self, business: Any) -> BusinessSearchRequest:
        """Build a business search request from the business object."""
        name = self._business_name(business)
        category = self._business_category(business)
        address = self._business_address(business)
        query_parts = [name]
        if category:
            query_parts.append(category)
        if address:
            query_parts.append(address)
        query = " ".join(part for part in query_parts if part)
        return BusinessSearchRequest(query=query, location=address, category=category, limit=10)

    def _select_business_result(self, target_business: Any, search_results: list[Any]) -> Any | None:
        """Select the best matching business from search results."""
        if not search_results:
            return None

        target_name = self._business_name(target_business).lower().strip()
        exact_matches: list[Any] = []
        partial_matches: list[Any] = []

        for result in search_results:
            result_name = self._business_name(result).lower().strip()
            if not result_name:
                continue
            if result_name == target_name:
                exact_matches.append(result)
            elif target_name in result_name or result_name in target_name:
                partial_matches.append(result)

        if exact_matches:
            return max(exact_matches, key=self._business_match_score)
        if partial_matches:
            return max(partial_matches, key=self._business_match_score)
        return search_results[0]

    def _business_match_score(self, business: Any) -> int:
        """Score a business result for selection purposes."""
        score = 0
        if self._extract_website(business):
            score += 3
        if self._extract_email(business) or self._extract_phone(business):
            score += 2
        if getattr(business, "metadata", None):
            score += 1
        return score

    def _extract_website(self, business: Any) -> Optional[str]:
        """Extract website URL from business object."""
        if hasattr(business, "website") and business.website:
            if hasattr(business.website, "url") and business.website.url:
                return business.website.url
            if isinstance(business.website, str):
                return business.website
        if hasattr(business, "contact") and getattr(business.contact, "website", None):
            return business.contact.website
        metadata = getattr(business, "metadata", None) or {}
        for key in ("website", "url", "site"):
            value = metadata.get(key)
            if isinstance(value, str) and value:
                return value
        return None

    def _extract_email(self, business: Any) -> Optional[str]:
        """Extract email from business object."""
        if hasattr(business, "contact") and business.contact:
            email = getattr(business.contact, "email", None)
            if email:
                return email
        metadata = getattr(business, "metadata", None) or {}
        email = metadata.get("email")
        return email if isinstance(email, str) and email else None

    def _extract_phone(self, business: Any) -> Optional[str]:
        """Extract phone number from business object."""
        if hasattr(business, "contact") and business.contact:
            phone = getattr(business.contact, "phone", None)
            if phone:
                return phone
        metadata = getattr(business, "metadata", None) or {}
        phone = metadata.get("phone")
        return phone if isinstance(phone, str) and phone else None

    def _extract_social_url(self, business: Any, platform: str) -> Optional[str]:
        """Extract social media URL from business metadata."""
        metadata = getattr(business, "metadata", None) or {}
        if platform in metadata:
            return metadata[platform]
        social_media = metadata.get("social_media", {})
        if isinstance(social_media, dict) and platform in social_media:
            return social_media[platform]
        return None

    def _extract_google_maps_url(self, business: Any) -> Optional[str]:
        """Extract Google Maps URL from business object or metadata."""
        metadata = getattr(business, "metadata", None) or {}
        for key in ("google_maps_url", "google_maps", "maps_url"):
            value = metadata.get(key)
            if isinstance(value, str) and value:
                return value
        return None

    def _calculate_opportunity_score(self, business: Any) -> int:
        """Calculate an opportunity score based on data completeness and quality."""
        score = 0
        if self._extract_website(business):
            score += 25
        if self._extract_email(business):
            score += 25
        if self._extract_phone(business):
            score += 20
        social_platforms = ["facebook", "instagram", "linkedin", "twitter"]
        social_count = sum(1 for platform in social_platforms if self._extract_social_url(business, platform))
        if social_count > 0:
            score += min(15, social_count * 5)
        return min(100, score)

    def _generate_research_summary(self, business: Any, website: Optional[str], email: Optional[str], phone: Optional[str]) -> str:
        """Generate a human-readable summary of the research findings."""
        name = self._business_name(business) or "the business"
        parts = [f"Research completed for {name}"]
        details: list[str] = []
        if website:
            details.append(f"website: {website}")
        if email:
            details.append(f"email: {email}")
        if phone:
            details.append(f"phone: {phone}")
        if details:
            parts.append("Found: " + ", ".join(details))
        else:
            parts.append("Limited contact information available")
        return ". ".join(parts) + "."

    def _build_result(
        self,
        business: Any,
        website: Optional[str],
        email: Optional[str],
        phone: Optional[str],
        instagram_url: Optional[str],
        facebook_url: Optional[str],
        linkedin_url: Optional[str],
        google_maps_url: Optional[str],
        opportunity_score: int,
        summary: str,
        status: str,
        metadata: Optional[dict[str, Any]],
    ) -> BusinessResearchResult:
        """Create a BusinessResearchResult from the collected data."""
        return BusinessResearchResult(
            business_id=self._business_id(business) or "",
            website=website,
            email=email,
            phone=phone,
            instagram_url=instagram_url,
            facebook_url=facebook_url,
            linkedin_url=linkedin_url,
            google_maps_url=google_maps_url,
            opportunity_score=opportunity_score,
            summary=summary,
            status=status,
            metadata=metadata or {},
        )

    def _publish_researched_event(self, request: BusinessResearchRequest, provider_name: str, result: BusinessResearchResult) -> None:
        """Publish a BusinessResearchedEvent to the kernel."""
        try:
            event = BusinessResearchedEvent(
                request=request,
                business_id=self._business_id(request.business) or request.business.business_id,
                metadata={"provider": provider_name, "result_status": result.status},
                payload={
                    "request": request,
                    "provider": provider_name,
                    "result": result,
                },
            )
            base_event = Event(
                event_id=event.event_id,
                event_type=event.event_type,
                source=event.source,
                payload=event.payload,
            )
            self.kernel.publish(base_event)
            self.logger.debug("Published BusinessResearchedEvent: %s", event.event_id)
        except Exception as exc:  # noqa: BLE001
            self.logger.error("Failed to publish research event: %s", exc)