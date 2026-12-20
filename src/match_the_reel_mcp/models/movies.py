from typing import Literal, Optional
from pydantic import BaseModel, Field


class MovieBase(BaseModel):
    tmdb_id: int = Field(..., description="The TMDB ID of the movie")
    title: str = Field(..., description="The title of the movie")
    poster_path: Optional[str] = Field(None, description="The poster path for the movie")
    release_date: Optional[str] = Field(None, description="The release date of the movie")


class WatchlistMovie(MovieBase):
    status: Literal["to_watch", "watched"] = Field(
        "to_watch", description="The status of the movie in the watchlist"
    )
    added_at: str = Field(..., description="When the movie was added to the watchlist")


class AddToWatchlistRequest(MovieBase):
    pass


class UpdateMovieStatusRequest(BaseModel):
    tmdb_id: int = Field(..., description="The TMDB ID of the movie to update")
    status: Literal["to_watch", "watched"] = Field(..., description="The new status")


class WatchlistResponse(BaseModel):
    movies: list[WatchlistMovie] = Field(default_factory=list)
