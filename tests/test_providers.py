from nexus.providers.interfaces.provider import BusinessDataProvider
from nexus.providers.models.business import Business, BusinessSearchRequest, BusinessSearchResult, ContactInformation, Location, WebsiteInformation
from nexus.providers.services.provider_manager import ProviderManager


class DummyProvider(BusinessDataProvider):
    def search_businesses(self, request: BusinessSearchRequest) -> list[BusinessSearchResult]:
        return []

    def get_business(self, business_id: str) -> Business | None:
        return None

    def health_check(self) -> dict[str, str]:
        return {"status": "ok"}


def test_provider_registration_and_lookup() -> None:
    manager = ProviderManager()
    provider = DummyProvider()

    manager.register_provider("dummy", provider)

    assert manager.get_provider("dummy") is provider
    assert manager.list_providers() == ["dummy"]
    assert manager.get_default_provider() is provider


def test_business_models_can_be_created() -> None:
    business = Business(
        business_id="biz-1",
        name="Example Studio",
        category="Design",
        location=Location(city="Milan", country="Italy"),
        contact=ContactInformation(phone="123456", website="https://example.com"),
        website=WebsiteInformation(url="https://example.com", title="Example"),
    )

    request = BusinessSearchRequest(query="studio", location="Milan", category="Design", limit=5)
    result = BusinessSearchResult(business_id="biz-1", name="Example Studio", category="Design")

    assert business.business_id == "biz-1"
    assert request.limit == 5
    assert result.name == "Example Studio"
