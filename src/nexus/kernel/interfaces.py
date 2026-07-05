from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class ManagerProtocol(ABC):
    """Protocol-like abstract base for future Nexus managers.

    The kernel stores these as registered placeholders without tying itself to concrete
    implementations.
    """

    @abstractmethod
    def initialize(self) -> None:
        """Initialize the manager."""
        raise NotImplementedError
