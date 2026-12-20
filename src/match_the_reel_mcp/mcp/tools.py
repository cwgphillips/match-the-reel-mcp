from datetime import datetime, UTC
from typing import Annotated

from mcp.server.lowlevel import Server
import mcp.types as types
from pydantic import Field

from match_the_reel_mcp.firebase import get_firestore_client
from match_the_reel_mcp.mcp.context import user_uid_cv
from match_the_reel_mcp.models.movies import (
    AddToWatchlistRequest,
    UpdateMovieStatusRequest,
    WatchlistMovie,
    WatchlistResponse,
)

async def handle_list_tools(context, params) -> types.ListToolsResult:
    """
    List available tools.
    """
    return types.ListToolsResult(
        tools=[
            types.Tool(
                name="get_watchlist",
                description="Retrieve the authenticated user's movie watchlist.",
                inputSchema=WatchlistResponse.model_json_schema(),
            ),
            types.Tool(
                name="add_to_watchlist",
                description="Add a movie to the user's watchlist.",
                inputSchema=AddToWatchlistRequest.model_json_schema(),
            ),
            types.Tool(
                name="update_movie_status",
                description="Update the status (e.g., 'watched') of a movie in the watchlist.",
                inputSchema=UpdateMovieStatusRequest.model_json_schema(),
            ),
        ]
    )

async def handle_call_tool(context, params: types.CallToolRequestParams) -> types.CallToolResult:
    """
    Handle tool calls.
    """
    uid = user_uid_cv.get()
    if not uid:
        raise ValueError("User not authenticated")

    db = get_firestore_client()
    name = params.name
    arguments = params.arguments

    if name == "get_watchlist":
        watchlist_ref = db.collection("users").document(uid).collection("watchlist")
        docs = watchlist_ref.stream()

        movies = []
        for doc in docs:
            movies.append(WatchlistMovie(**doc.to_dict()))

        # Sort by added_at descending
        movies.sort(key=lambda x: x.added_at, reverse=True)
        response = WatchlistResponse(movies=movies)
        return types.CallToolResult(content=[types.TextContent(type="text", text=response.model_dump_json())])

    elif name == "add_to_watchlist":
        if not arguments:
            raise ValueError("Missing arguments")
        movie = AddToWatchlistRequest(**arguments)
        movie_id = str(movie.tmdb_id)
        watchlist_ref = db.collection("users").document(uid).collection("watchlist")
        
        doc_ref = watchlist_ref.document(movie_id)
        
        watchlist_movie = WatchlistMovie(
            **movie.model_dump(),
            status="to_watch",
            added_at=datetime.now(UTC).isoformat()
        )
        
        doc_ref.set(watchlist_movie.model_dump())
        return types.CallToolResult(content=[types.TextContent(type="text", text=f"Added '{movie.title}' to your watchlist.")])

    elif name == "update_movie_status":
        if not arguments:
            raise ValueError("Missing arguments")
        update = UpdateMovieStatusRequest(**arguments)
        movie_id = str(update.tmdb_id)
        doc_ref = db.collection("users").document(uid).collection("watchlist").document(movie_id)
        
        if not doc_ref.get().exists:
            return types.CallToolResult(content=[types.TextContent(type="text", text=f"Movie with ID {update.tmdb_id} not found in your watchlist.")])
        
        doc_ref.update({"status": update.status})
        return types.CallToolResult(content=[types.TextContent(type="text", text=f"Updated status of movie {update.tmdb_id} to '{update.status}'.")])

    else:
        raise ValueError(f"Unknown tool: {name}")

mcp_server = Server(
    "match-the-reel",
    on_list_tools=handle_list_tools,
    on_call_tool=handle_call_tool
)
