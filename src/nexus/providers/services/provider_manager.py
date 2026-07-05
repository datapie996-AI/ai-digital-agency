from __future__ import annotations

from typing import Any

from nexus.providers.interfaces.provider import BusinessDataProvider


class ProviderManager:
    """Registry and selector for business-data providers.

    The manager is intentionally lightweight and does not perform any API work.
    """

    def __init__(self) -> None:
        self._providers: dict[str, BusinessDataProvider] = {}

    def register_provider(self, name: str, provider: BusinessDataProvider) -> None:
        """Register a provider instance under a logical name."""
        self._providers[name] = provider

    def get_provider(self, name: str) -> BusinessDataProvider | None:
        """Retrieve a registered provider by name."""
        return self._providers.get(name)

    def list_providers(self) -> list[str]:
        """Return registered provider names."""
        return sorted(self._providers)

    def get_default_provider(self) -> BusinessDataProvider | None:
        """Return the first registered provider if one exists."""
        if not self._providers:
            return None
        return self._providers[self.list_providers()[0]]
