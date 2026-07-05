from dataclasses import dataclass, field
from typing import Any

from nexus.employees.models.capabilities import Capability
from nexus.employees.models.goals import Goal
from nexus.employees.models.kpis import KPI
from nexus.employees.models.permissions import Permission


@dataclass(slots=True)
class EmployeeManifest:
    """Declarative employee manifest describing identity, capabilities, and configuration."""

    employee_id: str
    name: str
    department: str
    role: str
    version: str
    manager: str
    description: str
    capabilities: list[Capability] = field(default_factory=list)
    permissions: list[Permission] = field(default_factory=list)
    goals: list[Goal] = field(default_factory=list)
    kpis: list[KPI] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
