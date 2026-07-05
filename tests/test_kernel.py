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
