"""Provider foundation for future external business data integrations."""

from nexus.providers.interfaces.provider import BusinessDataProvider
from nexus.providers.models.business import Business, BusinessSearchRequest, BusinessSearchResult, ContactInformation, Location, WebsiteInformation
from nexus.providers.services.provider_manager import ProviderManager

__all__ = [
    "Business",
    "BusinessDataProvider",
    "BusinessSearchRequest",
    "BusinessSearchResult",
    "ContactInformation",
    "Location",
    "ProviderManager",
    "WebsiteInformation",
]
