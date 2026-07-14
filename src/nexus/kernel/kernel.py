from __future__ import annotations

import logging
from typing import Any

from nexus.kernel.event_bus import EventBus
from nexus.kernel.events import Event
from nexus.kernel.interfaces import ManagerProtocol


class NexusKernel:
    """Central coordination layer for the Nexus platform.

    The kernel owns platform startup, manager registration, and in-memory event routing.
    It intentionally does not implement business logic.
    """

    def __init__(self) -> None:
        self.logger = logging.getLogger("nexus.kernel")
        self._event_bus = EventBus()
        self._managers: dict[str, ManagerProtocol] = {}
        self._started = False
        self._registered_employees: dict[str, Any] = {}
        self._registered_platforms: dict[str, Any] = {}
        self._registered_connectors: dict[str, Any] = {}
        self._provider_manager: Any | None = None
        self._commands = [
            "discover_businesses",
            "view_employees",
            "view_platforms",
            "view_connectors",
            "system_status",
            "exit",
        ]

    def initialize(self) -> None:
        """Initialize the kernel runtime and register default components."""
        self.logger.info("Kernel starting")
        self.register_default_components()
        self._started = True
        self.logger.info("Kernel started")

    def start(self) -> None:
        """Start the kernel."""
        if not self._started:
            self.initialize()
        self.logger.info("Kernel ready")

    def shutdown(self) -> None:
        """Shutdown the kernel gracefully."""
        self._started = False
        self.logger.info("Kernel shutting down")

    def register_manager(self, name: str, manager: ManagerProtocol) -> None:
        """Register a manager with the kernel."""
        self._managers[name] = manager
        self.logger.info("Manager registered: %s", name)

    def get_manager(self, name: str) -> ManagerProtocol | None:
        """Return a registered manager by name."""
        return self._managers.get(name)

    def register_default_components(self) -> None:
        """Register the existing employee, platform, and connector components for runtime integration."""
        if self._registered_employees or self._registered_platforms or self._registered_connectors:
            return

        from nexus.browser.browser import BrowserController
        from nexus.connectors.google_maps.connector import GoogleMapsConnector
        from nexus.employees.lead_discovery.employee import LeadDiscoveryEmployee
        from nexus.providers.services.provider_manager import ProviderManager

        browser_controller = BrowserController()
        provider_manager = ProviderManager()
        connector = GoogleMapsConnector(browser_controller=browser_controller)
        provider_manager.register_provider("google_maps", connector)

        employee = LeadDiscoveryEmployee(provider_manager=provider_manager, kernel=self)

        self._provider_manager = provider_manager
        self.register_platform("browser_platform", browser_controller)
        self.register_platform("provider_framework", provider_manager)
        self.register_connector("google_maps", connector)
        self.register_employee("lead-discovery-specialist", employee)

    def register_employee(self, name: str, employee: Any) -> None:
        """Register an employee instance with the kernel."""
        self._registered_employees[name] = employee
        self.logger.info("Employee registered: %s", name)

    def register_platform(self, name: str, platform: Any) -> None:
        """Register a platform instance with the kernel."""
        self._registered_platforms[name] = platform
        self.logger.info("Platform registered: %s", name)

    def register_connector(self, name: str, connector: Any) -> None:
        """Register a connector instance with the kernel."""
        self._registered_connectors[name] = connector
        self.logger.info("Connector registered: %s", name)

    def get_status(self) -> dict[str, Any]:
        """Return the runtime status summary expected by the operator console."""
        return {
            "kernel_status": "running" if self._started else "stopped",
            "loaded_employees": self.get_registered_employees(),
            "loaded_connectors": self.get_registered_connectors(),
            "loaded_platforms": self.get_registered_platforms(),
        }

    def get_registered_employees(self) -> list[str]:
        """Return the registered employee names."""
        return [self._employee_name(employee) for employee in self._registered_employees.values()]

    def get_registered_platforms(self) -> list[str]:
        """Return the registered platform names."""
        return [self._component_name(name, component) for name, component in self._registered_platforms.items()]

    def get_registered_connectors(self) -> list[str]:
        """Return the registered connector names."""
        return [self._component_name(name, component) for name, component in self._registered_connectors.items()]

    def get_available_commands(self) -> list[str]:
        """Return the console command surface exposed by the kernel."""
        return list(self._commands)

    def dispatch_command(self, command_name: str, payload: Any = None) -> Any:
        """Dispatch a console command to the appropriate registered component."""
        self.logger.debug("Received command: %s, payload type: %s", command_name, type(payload).__name__ if payload is not None else None)
        if command_name == "discover_businesses":
            from nexus.employees.lead_discovery.models import LeadDiscoveryRequest

            if not isinstance(payload, LeadDiscoveryRequest):
                raise TypeError("discover_businesses requires a LeadDiscoveryRequest")
            employee = self._registered_employees.get("lead-discovery-specialist")
            if employee is None:
                return {"status": "error", "message": "Lead discovery employee is not registered"}
            # Use the instance logger instead of an undefined global name.
            self.logger.debug("Dispatching to LeadDiscoveryEmployee.execute()")
            return employee.execute(payload)

        if command_name == "view_employees":
            return {"status": "ok", "employees": self.get_registered_employees()}

        if command_name == "view_platforms":
            return {"status": "ok", "platforms": self.get_registered_platforms()}

        if command_name == "view_connectors":
            return {"status": "ok", "connectors": self.get_registered_connectors()}

        if command_name == "system_status":
            return self.get_status()

        if command_name == "exit":
            return {"status": "ok", "message": "shutdown"}

        return {"status": "error", "message": f"Unknown command: {command_name}"}

    def execute_command(self, command_name: str, payload: Any = None) -> Any:
        """Backward-compatible wrapper for dispatching console commands."""
        return self.dispatch_command(command_name, payload)

    def publish(self, event: Event) -> None:
        """Publish an event through the in-memory event bus."""
        self.logger.info("Event published: %s", event.event_type)
        self._event_bus.publish(event)

    def subscribe(self, event_type: str, handler: Any) -> None:
        """Subscribe a handler to an event type."""
        self._event_bus.subscribe(event_type, handler)
        self.logger.info("Event subscription registered: %s", event_type)

    def _employee_name(self, employee: Any) -> str:
        if hasattr(employee, "profile") and hasattr(employee.profile, "name"):
            return employee.profile.name
        return getattr(employee, "__class__", type(employee)).__name__

    def _component_name(self, name: str, component: Any) -> str:
        if name == "browser_platform":
            return "Browser Platform"
        if name == "provider_framework":
            return "Provider Framework"
        if name == "google_maps":
            return "Google Maps Connector"
        return getattr(component, "__class__", type(component)).__name__
