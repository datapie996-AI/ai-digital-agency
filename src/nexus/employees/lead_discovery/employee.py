from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Optional

from nexus.employees.lead_discovery.models import LeadDiscoveryRequest, LeadDiscoveryResult
from nexus.employees.lead_discovery.service import LeadDiscoveryService
from nexus.employees.models.employee import Employee
from nexus.employees.models.manifest import EmployeeManifest
from nexus.kernel.kernel import NexusKernel
from nexus.providers.services.provider_manager import ProviderManager
from logging import getLogger

class LeadDiscoveryEmployee(Employee):
    """Employee responsible only for discovering businesses through the provider framework."""

    def __init__(self, provider_manager: ProviderManager, kernel: NexusKernel) -> None:
        manifest = EmployeeManifest(
            employee_id="lead-discovery-specialist",
            name="Lead Discovery Specialist",
            department="sales",
            role="lead_discovery",
            version="0.1.0",
            manager="company-brain",
            description="Discovers businesses through provider integrations.",
            metadata={"provider_framework": True},
        )
        super().__init__(manifest)
        self.provider_manager = provider_manager
        self.kernel = kernel
        self.service = LeadDiscoveryService(provider_manager=provider_manager, kernel=kernel)
        self.logger = getLogger(__name__)

    def initialize(self) -> None:
        """Initialize the employee and mark it as ready."""
        self.runtime.status = "initialized"
        self.runtime.runtime_metadata["initialized_at"] = datetime.now(timezone.utc).isoformat()

    def activate(self) -> None:
        """Activate the employee."""
        self.runtime.status = "active"

    def deactivate(self) -> None:
        """Deactivate the employee."""
        self.runtime.status = "inactive"

    def execute(self, payload: Optional[dict[str, Any] | LeadDiscoveryRequest] = None) -> dict[str, Any] | LeadDiscoveryResult:
        """Execute the discovery workflow."""
        request: LeadDiscoveryRequest | None
        if isinstance(payload, LeadDiscoveryRequest):
            request = payload
        elif isinstance(payload, dict):
            request = payload.get("request")
            if not isinstance(request, LeadDiscoveryRequest):
                raise TypeError("payload['request'] must be a LeadDiscoveryRequest")
        else:
            request = None

        if request is None:
            raise TypeError("A LeadDiscoveryRequest is required")

        self.logger.debug("Starting lead discovery for request: %s", request)
        self.runtime.status = "working"
        self.runtime.current_task = "discover_businesses"
        self.runtime.last_active = datetime.now(timezone.utc)
        result = self.service.discover(request)
        self.logger.debug("Lead discovery completed, found %d businesses", result.business_count)
        self.runtime.runtime_metadata["last_result_count"] = result.business_count
        self.runtime.status = "ready"
        return result

    def shutdown(self) -> None:
        """Shutdown the employee."""
        self.runtime.status = "shutdown"
