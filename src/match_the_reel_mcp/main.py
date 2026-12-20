import logging
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI
from uvicorn.middleware.proxy_headers import ProxyHeadersMiddleware

from match_the_reel_mcp.config import settings
from match_the_reel_mcp.firebase import initialize_firebase
from match_the_reel_mcp.auth.router import router as auth_router
from match_the_reel_mcp.mcp.router import router as mcp_router

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Handle startup and shutdown events.
    """
    logger.info("Starting up match-the-reel-mcp...")
    initialize_firebase()
    yield
    logger.info("Shutting down match-the-reel-mcp...")


app = FastAPI(
    title="Match the Reel MCP Server",
    description="Remote MCP server for match-the-reel application",
    version="0.1.0",
    lifespan=lifespan,
)

# Enable proxy headers for deployment behind Cloud Run/Load Balancer
app.add_middleware(ProxyHeadersMiddleware, trusted_hosts=["*"])

# Include routers
app.include_router(auth_router)
app.include_router(mcp_router)


@app.get("/health")
async def health_check() -> dict[str, str]:
    """
    Health check endpoint.
    """
    return {"status": "ok"}


def main() -> None:
    """
    Entry point for the application.
    """
    uvicorn.run(
        "match_the_reel_mcp.main:app",
        host="0.0.0.0",
        port=settings.PORT,
        reload=True,
    )


if __name__ == "__main__":
    main()
