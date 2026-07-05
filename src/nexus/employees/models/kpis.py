from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class KPI:
    """Declarative description of a future performance metric for an employee."""

    name: str
    description: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)
