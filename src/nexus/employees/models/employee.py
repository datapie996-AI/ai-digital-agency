from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Optional

from nexus.employees.models.capabilities import Capability
from nexus.employees.models.goals import Goal
from nexus.employees.models.kpis import KPI
from nexus.employees.models.manifest import EmployeeManifest
from nexus.employees.models.permissions import Permission
from nexus.employees.models.profile import EmployeeProfile
from nexus.employees.models.runtime import EmployeeRuntime


class Employee(ABC):
    """Abstract base class for all Nexus employees.

    Subclasses define specific behavior while this class defines the common lifecycle.
    """

    def __init__(self, manifest: EmployeeManifest) -> None:
        self.manifest = manifest
        self.profile = EmployeeProfile(
            employee_id=manifest.employee_id,
            name=manifest.name,
            department=manifest.department,
            role=manifest.role,
            version=manifest.version,
            manager=manifest.manager,
            description=manifest.description,
            metadata=manifest.metadata,
        )
        self.capabilities: list[Capability] = list(manifest.capabilities)
        self.permissions: list[Permission] = list(manifest.permissions)
        self.goals: list[Goal] = list(manifest.goals)
        self.kpis: list[KPI] = list(manifest.kpis)
        self.runtime = EmployeeRuntime()

    def initialize(self) -> None:
        """Initialize the employee instance."""
        raise NotImplementedError

    def activate(self) -> None:
        """Activate the employee instance."""
        raise NotImplementedError

    def deactivate(self) -> None:
        """Deactivate the employee instance."""
        raise NotImplementedError

    def execute(self, payload: Optional[dict[str, Any]] = None) -> dict[str, Any]:
        """Execute the employee's behavior.

        The base implementation does not define business logic.
        """
        raise NotImplementedError

    def shutdown(self) -> None:
        """Shutdown the employee instance gracefully."""
        raise NotImplementedError
