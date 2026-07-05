from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class Capability:
    """Declarative description of a capability an employee may possess."""

    name: str
    description: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)
