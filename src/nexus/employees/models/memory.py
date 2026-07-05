from abc import ABC, abstractmethod
from typing import Any


class MemoryInterface(ABC):
    """Reserved interface for future employee memory implementations."""

    @abstractmethod
    def store(self, key: str, value: Any) -> None:
        """Store a memory item for the employee."""
        raise NotImplementedError

    @abstractmethod
    def retrieve(self, key: str) -> Any:
        """Retrieve a stored memory item by key."""
        raise NotImplementedError
