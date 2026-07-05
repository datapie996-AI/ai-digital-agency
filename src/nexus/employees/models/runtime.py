from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Optional


@dataclass(slots=True)
class EmployeeRuntime:
    """Dynamic runtime state for a live employee instance."""

    status: str = "registered"
    current_task: Optional[str] = None
    last_active: Optional[datetime] = None
    runtime_metadata: dict[str, Any] = field(default_factory=dict)
