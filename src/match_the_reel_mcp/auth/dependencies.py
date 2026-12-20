from datetime import datetime, UTC
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from match_the_reel_mcp.firebase import get_firestore_client
from match_the_reel_mcp.models.oauth import OAuthToken

security = HTTPBearer()

async def get_current_user(
    token: Annotated[HTTPAuthorizationCredentials, Depends(security)]
) -> str:
    """
    FastAPI dependency to validate the Bearer token and return the Firebase UID.
    """
    db = get_firestore_client()
    token_doc = db.collection("oauth_tokens").document(token.credentials).get()
    
    if not token_doc.exists:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired access token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    token_data = OAuthToken(**token_doc.to_dict())
    
    if token_data.expires_at < datetime.now(UTC):
        # Optionally cleanup expired token
        db.collection("oauth_tokens").document(token.credentials).delete()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Access token has expired",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return token_data.uid
