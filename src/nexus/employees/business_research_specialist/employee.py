from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any, Optional

from nexus.employees.business_research_specialist.models import BusinessResearchRequest, BusinessResearchResult
from nexus.employees.business_research_specialist.service import BusinessResearchService
from nexus.employees.lead_discovery.models import NormalizedBusiness
from nexus.employees.models.employee import Employee
from nexus.employees.models.manifest import EmployeeManifest
from nexus.kernel.kernel import NexusKernel
from nexus.providers.services.provider_manager import ProviderManager


class BusinessResearchSpecialist(Employee):
    """Employee that enriches discovered businesses with lightweight research data."""

    def __init__(
        self,
        provider_manager: ProviderManager | None = None,
        kernel: NexusKernel | None = None,
    ) -> None:
        manifest = EmployeeManifest(
            employee_id="business-research-specialist",
            name="Business Research Specialist",
            department="research",
            role="business_research",
            version="0.1.0",
            manager="company-brain",
            description="Researches businesses to find contact details and public web presence.",
            metadata={"provider_framework": True},
        )
        super().__init__(manifest)
        self.provider_manager = provider_manager or ProviderManager()
        self.kernel = kernel or NexusKernel()
        self.service = BusinessResearchService(provider_manager=self.provider_manager, kernel=self.kernel)
        self.logger = logging.getLogger(__name__)

    def initialize(self) -> None:
        self.runtime.status = "initialized"
        self.runtime.runtime_metadata["initialized_at"] = datetime.now(timezone.utc).isoformat()

    def activate(self) -> None:
        self.runtime.status = "active"

    def deactivate(self) -> None:
        self.runtime.status = "inactive"

    def execute(self, payload: Optional[dict[str, Any] | BusinessResearchRequest | NormalizedBusiness] = None) -> BusinessResearchResult:
        """Execute business research for a NormalizedBusiness or a BusinessResearchRequest."""
        request: BusinessResearchRequest | None
        if isinstance(payload, BusinessResearchRequest):
            request = payload
        elif isinstance(payload, NormalizedBusiness):
            request = BusinessResearchRequest(business=payload)
        elif isinstance(payload, dict):
            payload_request = payload.get("request", payload)
            if isinstance(payload_request, BusinessResearchRequest):
                request = payload_request
            elif isinstance(payload_request, NormalizedBusiness):
                request = BusinessResearchRequest(business=payload_request)
            else:
                raise TypeError("payload['request'] must be a BusinessResearchRequest or NormalizedBusiness")
        else:
            request = None

        if request is None:
            raise TypeError("A BusinessResearchRequest or NormalizedBusiness is required")

        self.logger.debug("Starting business research for %s", request.business.business_name)
        self.runtime.status = "working"
        self.runtime.current_task = "research_business"
        self.runtime.last_active = datetime.now(timezone.utc)
        result = self.service.research(request)
        self.runtime.runtime_metadata["last_result_status"] = result.status
        self.runtime.status = "ready"
        return result

    def shutdown(self) -> None:
        self.runtime.status = "shutdown"