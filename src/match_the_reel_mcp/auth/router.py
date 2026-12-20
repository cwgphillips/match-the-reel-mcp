import hashlib
import secrets
from datetime import datetime, UTC, timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, HttpUrl

from match_the_reel_mcp.firebase import get_firestore_client
from match_the_reel_mcp.models.oauth import OAuthClient, AuthCode, OAuthToken

router = APIRouter(prefix="/auth", tags=["auth"])
templates = Jinja2Templates(directory="src/match_the_reel_mcp/auth/templates")

class ClientRegistrationRequest(BaseModel):
    client_name: str
    redirect_uris: list[HttpUrl]

class ClientRegistrationResponse(BaseModel):
    client_id: str
    client_secret: str
    client_name: str
    redirect_uris: list[str]

@router.post("/register", response_model=ClientRegistrationResponse)
async def register_client(registration: ClientRegistrationRequest):
    """
    Dynamic Client Registration (DCR) endpoint.
    """
    client_id = secrets.token_urlsafe(24)
    client_secret = secrets.token_urlsafe(48)
    
    client = OAuthClient(
        client_id=client_id,
        client_secret=client_secret,
        client_name=registration.client_name,
        redirect_uris=[str(u) for u in registration.redirect_uris]
    )
    
    db = get_firestore_client()
    db.collection("oauth_clients").document(client_id).set(client.model_dump())
    
    return ClientRegistrationResponse(
        client_id=client.client_id,
        client_secret=client.client_secret,
        client_name=client.client_name,
        redirect_uris=client.redirect_uris
    )

@router.get("/authorize", response_class=HTMLResponse)
async def authorize(
    request: Request,
    response_type: str,
    client_id: str,
    redirect_uri: str,
    scope: str,
    code_challenge: str,
    code_challenge_method: str = "S256",
    state: str = None
):
    """
    Authorisation endpoint. Enforces PKCE and renders consent screen.
    """
    if response_type != "code":
        raise HTTPException(status_code=400, detail="Only response_type=code is supported")
    
    if code_challenge_method != "S256":
        raise HTTPException(status_code=400, detail="Only S256 code_challenge_method is supported")

    db = get_firestore_client()
    client_doc = db.collection("oauth_clients").document(client_id).get()
    
    if not client_doc.exists:
        raise HTTPException(status_code=400, detail="Invalid client_id")
    
    client_data = client_doc.to_dict()
    if redirect_uri not in client_data["redirect_uris"]:
        raise HTTPException(status_code=400, detail="Invalid redirect_uri")

    # In a real app, we'd check if the user is logged into Firebase.
    # For this MCP implementation, we'll assume the user is authenticated 
    # and provide a mock UID, or in Stage 5, we'll hand off to the SPA.
    # For now, let's render the template.
    return templates.TemplateResponse(
        request=request,
        name="consent.html",
        context={
            "client_name": client_data["client_name"],
            "scope": scope,
            "client_id": client_id,
            "redirect_uri": redirect_uri,
            "code_challenge": code_challenge,
            "code_challenge_method": code_challenge_method,
            "state": state,
        },
    )

@router.post("/authorize")
async def process_consent(
    client_id: Annotated[str, Form()],
    redirect_uri: Annotated[str, Form()],
    scope: Annotated[str, Form()],
    code_challenge: Annotated[str, Form()],
    code_challenge_method: Annotated[str, Form()],
    uid: Annotated[str, Form()], # In Stage 5, this comes from Firebase Auth
    state: Annotated[str, Form()] = None,
    action: Annotated[str, Form()] = "allow"
):
    """
    Handle consent form submission.
    """
    if action != "allow":
        # Handle denial
        params = {"error": "access_denied"}
        if state:
            params["state"] = state
        query = "&".join(f"{k}={v}" for k, v in params.items())
        return RedirectResponse(url=f"{redirect_uri}?{query}", status_code=303)

    code = secrets.token_urlsafe(32)
    expires_at = datetime.now(UTC) + timedelta(minutes=10)
    
    auth_code = AuthCode(
        code=code,
        client_id=client_id,
        uid=uid,
        redirect_uri=redirect_uri,
        scope=scope,
        code_challenge=code_challenge,
        code_challenge_method=code_challenge_method,
        expires_at=expires_at
    )
    
    db = get_firestore_client()
    db.collection("authorization_codes").document(code).set(auth_code.model_dump())
    
    params = {"code": code}
    if state:
        params["state"] = state
    query = "&".join(f"{k}={v}" for k, v in params.items())
    return RedirectResponse(url=f"{redirect_uri}?{query}", status_code=303)

@router.post("/token")
async def issue_token(
    grant_type: Annotated[str, Form()],
    client_id: Annotated[str, Form()],
    client_secret: Annotated[str, Form()],
    code: Annotated[str, Form()] = None,
    code_verifier: Annotated[str, Form()] = None,
    refresh_token: Annotated[str, Form()] = None,
    redirect_uri: Annotated[str, Form()] = None
):
    """
    Token endpoint. Handles authorization_code and refresh_token grants.
    """
    db = get_firestore_client()
    client_doc = db.collection("oauth_clients").document(client_id).get()
    
    if not client_doc.exists or client_doc.to_dict()["client_secret"] != client_secret:
        raise HTTPException(status_code=401, detail="Invalid client credentials")

    if grant_type == "authorization_code":
        if not code or not code_verifier:
            raise HTTPException(status_code=400, detail="Missing code or code_verifier")
        
        code_doc = db.collection("authorization_codes").document(code).get()
        if not code_doc.exists:
            raise HTTPException(status_code=400, detail="Invalid or expired code")
        
        code_data = AuthCode(**code_doc.to_dict())
        if code_data.expires_at < datetime.now(UTC):
            db.collection("authorization_codes").document(code).delete()
            raise HTTPException(status_code=400, detail="Code expired")
        
        if code_data.client_id != client_id:
            raise HTTPException(status_code=400, detail="Client mismatch")

        # Verify PKCE
        # S256: code_challenge = BASE64URL-ENCODE(SHA256(ASCII(code_verifier)))
        sha256_hash = hashlib.sha256(code_verifier.encode("ascii")).digest()
        import base64
        expected_challenge = base64.urlsafe_b64encode(sha256_hash).decode("ascii").rstrip("=")
        
        if expected_challenge != code_data.code_challenge:
            raise HTTPException(status_code=400, detail="Invalid code_verifier")

        # Generate tokens
        uid = code_data.uid
        scope = code_data.scope
        # Delete code after use
        db.collection("authorization_codes").document(code).delete()

    elif grant_type == "refresh_token":
        if not refresh_token:
            raise HTTPException(status_code=400, detail="Missing refresh_token")
        
        token_query = db.collection("oauth_tokens").where("refresh_token", "==", refresh_token).limit(1).stream()
        token_doc = next(token_query, None)
        
        if not token_doc:
            raise HTTPException(status_code=400, detail="Invalid refresh_token")
        
        token_data = OAuthToken(**token_doc.to_dict())
        if token_data.client_id != client_id:
            raise HTTPException(status_code=400, detail="Client mismatch")
            
        uid = token_data.uid
        scope = token_data.scope
        # Delete old token
        db.collection("oauth_tokens").document(token_doc.id).delete()
    else:
        raise HTTPException(status_code=400, detail="Unsupported grant_type")

    # Issue new tokens
    access_token = secrets.token_urlsafe(32)
    new_refresh_token = secrets.token_urlsafe(48)
    expires_at = datetime.now(UTC) + timedelta(hours=1)
    
    new_token = OAuthToken(
        access_token=access_token,
        refresh_token=new_refresh_token,
        client_id=client_id,
        uid=uid,
        scope=scope,
        expires_at=expires_at
    )
    
    db.collection("oauth_tokens").document(access_token).set(new_token.model_dump())
    
    return {
        "access_token": access_token,
        "token_type": "Bearer",
        "expires_in": 3600,
        "refresh_token": new_refresh_token,
        "scope": scope
    }
