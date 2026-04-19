from fastapi import APIRouter, status

router = APIRouter(prefix="/health", tags=["health"])

@router.get("/")
async def health_check():
    """Service health check endpoint."""
    return {"status": "ok", "service": "reddit-archive"}