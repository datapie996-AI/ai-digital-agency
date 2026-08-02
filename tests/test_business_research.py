from nexus.employees.business_research_specialist.employee import BusinessResearchSpecialist
from nexus.employees.business_research_specialist.models import BusinessResearchRequest
from nexus.employees.lead_discovery.models import NormalizedBusiness
from nexus.kernel.kernel import NexusKernel
from nexus.providers.interfaces.provider import BusinessDataProvider
from nexus.providers.models.business import BusinessSearchRequest, BusinessSearchResult, Location
from nexus.providers.services.provider_manager import ProviderManager


class DummyProvider(BusinessDataProvider):
    def search_businesses(self, request: BusinessSearchRequest) -> list[BusinessSearchResult]:
        return [
            BusinessSearchResult(
                business_id="biz-1",
                name="Example Restaurant",
                category="Restaurant",
                location=Location(city="Rome", country="Italy"),
                metadata={
                    "address": "Via Roma 1",
                    "phone": "+39 06 123456",
                    "website": "https://example.com",
                    "email": "info@example.com",
                },
            )
        ]

    def get_business(self, business_id: str) -> object | None:
        return None

    def health_check(self) -> dict[str, str]:
        return {"status": "ok"}


def test_business_research_employee_uses_service_and_returns_research_result() -> None:
    kernel = NexusKernel()
    provider_manager = ProviderManager()
    provider_manager.register_provider("dummy", DummyProvider())

    employee = BusinessResearchSpecialist(provider_manager=provider_manager, kernel=kernel)

    request = BusinessResearchRequest(
        business=NormalizedBusiness(
            business_id="lead-1",
            business_name="Example Restaurant",
            business_category="Restaurant",
            address="Rome",
            provider="dummy",
        )
    )

    result = employee.execute(request)

    assert result.business_id == "lead-1"
    assert result.website == "https://example.com"
    assert result.phone == "+39 06 123456"
    assert result.email == "info@example.com"
    assert result.summary.startswith("Research completed")
