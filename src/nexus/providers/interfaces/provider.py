from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from nexus.providers.models.business import Business, BusinessSearchRequest, BusinessSearchResult


class BusinessDataProvider(ABC):
    """Abstract interface for external business-data providers.

    Concrete providers can implement this contract without changing the Nexus-facing models.
    """

    @abstractmethod
    def search_businesses(self, request: BusinessSearchRequest) -> list[BusinessSearchResult]:
        """Search for businesses using a generic request model."""
        raise NotImplementedError

    @abstractmethod
    def get_business(self, business_id: str) -> Business | None:
        """Retrieve a single business by a provider-agnostic identifier."""
        raise NotImplementedError

    @abstractmethod
    def health_check(self) -> dict[str, Any]:
        """Return a simple health payload for the provider."""
        raise NotImplementedError
