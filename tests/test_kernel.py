from nexus.employees.lead_discovery.models import LeadDiscoveryRequest
from nexus.kernel.events import Event
from nexus.kernel.interfaces import ManagerProtocol
from nexus.kernel.kernel import NexusKernel


class PlaceholderManager(ManagerProtocol):
    def initialize(self) -> None:
        return None


def test_kernel_initializes_and_registers_manager() -> None:
    kernel = NexusKernel()

    kernel.initialize()
    manager = PlaceholderManager()
    kernel.register_manager("employee_manager", manager)

    assert kernel.get_manager("employee_manager") is manager


def test_kernel_publishes_and_delivers_events() -> None:
    kernel = NexusKernel()
    received: list[Event] = []

    def handler(event: Event) -> None:
        received.append(event)

    kernel.subscribe("system.ready", handler)

    event = Event(
        event_id="evt-1",
        event_type="system.ready",
        source="test",
        payload={"status": "ok"},
    )
    kernel.publish(event)

    assert received == [event]


def test_kernel_exposes_status_and_registers_default_components() -> None:
    kernel = NexusKernel()
    kernel.initialize()

    status = kernel.get_status()

    assert status["kernel_status"] == "running"
    assert "Lead Discovery Specialist" in status["loaded_employees"]
    assert "Google Maps Connector" in status["loaded_connectors"]
    assert "Browser Platform" in status["loaded_platforms"]


def test_kernel_dispatches_discovery_commands() -> None:
    kernel = NexusKernel()
    kernel.initialize()

    request = LeadDiscoveryRequest(country="Italy", city="Rome", business_category="Restaurant", max_results=5)
    result = kernel.dispatch_command("discover_businesses", request)

    assert result.business_count >= 0
    assert result.provider_used in {None, "google_maps"}
