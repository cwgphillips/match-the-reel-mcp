from datetime import datetime, UTC
from typing import Optional
from pydantic import BaseModel, Field


class OAuthClient(BaseModel):
    """
    Represents an OAuth 2.1 client registered with the server.
    """
    client_id: str
    client_secret: str
    client_name: str
    redirect_uris: list[str]
    grant_types: list[str] = ["authorization_code", "refresh_token"]
    response_types: list[str] = ["code"]
    scope: str = "mcp"
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class AuthCode(BaseModel):
    """
    Represents a temporary authorization code.
    """
    code: str
    client_id: str
    uid: str  # Firebase user ID
    redirect_uri: str
    scope: str
    code_challenge: str
    code_challenge_method: str = "S256"
    expires_at: datetime


class OAuthToken(BaseModel):
    """
    Represents an access and refresh token pair.
    """
    access_token: str
    refresh_token: Optional[str] = None
    client_id: str
    uid: str  # Firebase user ID
    scope: str
    token_type: str = "Bearer"
    expires_at: datetime
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
