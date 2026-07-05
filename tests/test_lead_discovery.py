from nexus.kernel.kernel import NexusKernel
from nexus.providers.interfaces.provider import BusinessDataProvider
from nexus.providers.models.business import BusinessSearchRequest, BusinessSearchResult, Location
from nexus.providers.services.provider_manager import ProviderManager
from nexus.employees.lead_discovery.employee import LeadDiscoveryEmployee
from nexus.employees.lead_discovery.models import LeadDiscoveryRequest
from nexus.employees.lead_discovery.events import BusinessesDiscoveredEvent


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
                    "phone": "123456",
                    "website": "https://example.com",
                },
            )
        ]

    def get_business(self, business_id: str) -> object | None:
        return None

    def health_check(self) -> dict[str, str]:
        return {"status": "ok"}


def test_lead_discovery_employee_discovers_and_normalizes_businesses() -> None:
    kernel = NexusKernel()
    provider_manager = ProviderManager()
    provider_manager.register_provider("dummy", DummyProvider())

    received_events: list[BusinessesDiscoveredEvent] = []

    def handler(event: BusinessesDiscoveredEvent) -> None:
        received_events.append(event)

    kernel.subscribe("businesses.discovered", handler)

    employee = LeadDiscoveryEmployee(
        provider_manager=provider_manager,
        kernel=kernel,
    )

    request = LeadDiscoveryRequest(
        country="Italy",
        city="Rome",
        business_category="Restaurant",
        search_radius_km=25,
        max_results=10,
    )

    result = employee.execute(request)

    assert result.provider_used == "dummy"
    assert result.businesses[0].business_name == "Example Restaurant"
    assert result.businesses[0].business_category == "Restaurant"
    assert result.businesses[0].provider == "dummy"
    assert result.business_count == 1
    assert len(received_events) == 1
    assert received_events[0].business_count == 1
