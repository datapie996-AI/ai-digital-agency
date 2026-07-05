from fastapi import FastAPI

from nexus.api.health import router as health_router
from nexus.config.settings import get_settings
from nexus.logging.setup import configure_logging

configure_logging()
settings = get_settings()

app = FastAPI(
    title="Nexus",
    version="0.1.0",
    description="Foundation API for the AI Digital Agency platform.",
)

app.include_router(health_router)


@app.get("/")
def root() -> dict[str, str]:
    """Return a simple service descriptor."""
    return {
        "service": "Nexus",
        "status": "running",
        "environment": settings.environment,
    }
