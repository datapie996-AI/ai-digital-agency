import logging
import sys
from typing import Final

from nexus.config.settings import get_settings

DEFAULT_FORMAT: Final[str] = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"


def configure_logging() -> None:
    """Configure structured logging for the application."""
    settings = get_settings()
    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper(), logging.INFO),
        format=DEFAULT_FORMAT,
        stream=sys.stdout,
        force=True,
    )
