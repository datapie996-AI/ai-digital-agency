from dataclasses import dataclass
from typing import Optional


@dataclass(slots=True)
class EmployeeProfile:
    """Static identity and configuration describing an employee."""

    employee_id: str
    name: str
    department: str
    role: str
    version: str
    manager: str
    description: str
    metadata: Optional[dict[str, object]] = None
