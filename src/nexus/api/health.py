from fastapi import APIRouter

router = APIRouter()


@router.get("/health")
def health() -> dict[str, str]:
    """Return the health status of the Nexus platform."""
    return {
        "status": "healthy",
        "platform": "Nexus",
        "version": "0.1.0",
    }
