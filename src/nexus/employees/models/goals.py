from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class Goal:
    """Declarative description of the purpose an employee serves."""

    name: str
    description: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)
