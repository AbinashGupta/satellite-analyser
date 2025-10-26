"""FastAPI main application."""

import multiprocessing
import sys
import os
from pathlib import Path

# Fix for Python 3.13 on macOS - set multiprocessing start method before any imports
# that might use multiprocessing (like ChromaDB)
try:
    multiprocessing.set_start_method('fork', force=True)
except RuntimeError:
    # Already set, ignore
    pass

# Load environment variables from .env file BEFORE any other imports
from dotenv import load_dotenv
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(dotenv_path=env_path)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger

from backend.config import settings
from backend.api import routes, websocket

# Configure logging
logger.remove()
logger.add(sys.stderr, level="INFO")
logger.add("logs/backend_{time}.log", rotation="1 day", level="DEBUG")

# Create FastAPI app
app = FastAPI(
    title="Satellite Analyser API",
    description="AI-powered stock analysis API",
    version="0.1.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(routes.router, prefix="/api", tags=["api"])
app.include_router(websocket.router, tags=["websocket"])


@app.on_event("startup")
async def startup_event():
    """Startup event."""
    logger.info("Starting Satellite Analyser API")
    logger.info(f"CORS origins: {settings.cors_origins}")


@app.on_event("shutdown")
async def shutdown_event():
    """Shutdown event."""
    logger.info("Shutting down Satellite Analyser API")


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Satellite Analyser API",
        "version": "0.1.0",
        "docs": "/docs"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=True,
        ws_ping_interval=settings.ws_heartbeat_interval
    )

