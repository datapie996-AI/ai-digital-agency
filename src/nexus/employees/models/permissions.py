from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class Permission:
    """Declarative description of an access permission an employee may require."""

    name: str
    description: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)
