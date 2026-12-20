from fastapi import APIRouter, Depends, Request
from mcp.server.sse import SseServerTransport

from match_the_reel_mcp.auth.dependencies import get_current_user
from match_the_reel_mcp.mcp.context import user_uid_cv
from match_the_reel_mcp.mcp.tools import mcp_server

router = APIRouter(prefix="/mcp", tags=["MCP"])

transport = SseServerTransport("/mcp/messages")


@router.get("/sse")
async def handle_sse(
    request: Request,
    uid: str = Depends(get_current_user),
):
    """
    Handle the MCP SSE connection.
    """
    async with transport.connect_sse(
        request.scope, request.receive, request._send
    ) as (read_stream, write_stream):
        token = user_uid_cv.set(uid)
        try:
            await mcp_server.run(
                read_stream,
                write_stream,
                mcp_server.create_initialization_options(),
            )
        finally:
            user_uid_cv.reset(token)


@router.post("/messages")
async def handle_messages(
    request: Request,
    uid: str = Depends(get_current_user),
):
    """
    Handle MCP messages over HTTP.
    """
    token = user_uid_cv.set(uid)
    try:
        return await transport.handle_post_message(
            request.scope, request.receive, request._send
        )
    finally:
        user_uid_cv.reset(token)
