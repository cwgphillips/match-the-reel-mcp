import http

import pytest
from httpx import ASGITransport, AsyncClient

from match_the_reel_mcp.main import app


@pytest.mark.asyncio
async def test_health_check() -> None:
    """
    Test the health check endpoint.
    """
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        response = await ac.get("/health")
    
    assert response.status_code == http.HTTPStatus.OK
    assert response.json() == {"status": "ok"}
