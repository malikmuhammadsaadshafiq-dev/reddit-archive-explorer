"""FastAPI application entry point for Reddit Archive service."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging

from database import init_db
from routes.health import router as health_router
from routes.search import router as search_router
from routes.posts import router as posts_router
from routes.download import router as download_router

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app with no root vercel.json (required for Vercel)
app = FastAPI(
    title="Reddit Archive API",
    description="Self-hosted Reddit archive service",
    version="1.0.0",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health_router)
app.include_router(search_router)
app.include_router(posts_router)
app.include_router(download_router)

@app.on_event("startup")
async def startup_event():
    """Initialize database on startup."""
    logger.info("Starting up Reddit Archive API...")
    try:
        await init_db()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")

@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Reddit Archive API",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "search": "/api/search",
            "posts": "/api/post/{id}",
            "subreddits": "/api/subreddits",
            "download": "/api/download"
        }
    }

# Vercel serverless handler
handler = app

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "index:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )