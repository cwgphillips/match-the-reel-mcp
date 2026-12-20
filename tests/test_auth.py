import hashlib
import base64
import secrets
from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient
from match_the_reel_mcp.main import app

client = TestClient(app)

@pytest.fixture
def mock_firestore():
    with patch("match_the_reel_mcp.auth.router.get_firestore_client") as mock_get:
        mock_db = MagicMock()
        mock_get.return_value = mock_db
        yield mock_db

def test_register_client(mock_firestore):
    response = client.post(
        "/auth/register",
        json={
            "client_name": "Test Client",
            "redirect_uris": ["https://example.com/callback"]
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "client_id" in data
    assert "client_secret" in data
    assert data["client_name"] == "Test Client"
    assert data["redirect_uris"] == ["https://example.com/callback"]
    
    # Check Firestore call
    mock_firestore.collection.assert_called_with("oauth_clients")

def test_authorize_get(mock_firestore):
    # Mock client lookup
    mock_client_doc = MagicMock()
    mock_client_doc.exists = True
    mock_client_doc.to_dict.return_value = {
        "client_name": "Test Client",
        "redirect_uris": ["https://example.com/callback"]
    }
    mock_firestore.collection().document().get.return_value = mock_client_doc
    
    response = client.get(
        "/auth/authorize",
        params={
            "response_type": "code",
            "client_id": "test-client",
            "redirect_uri": "https://example.com/callback",
            "scope": "mcp",
            "code_challenge": "challenge",
            "code_challenge_method": "S256"
        }
    )
    assert response.status_code == 200
    assert "Authorise Test Client" in response.text

def test_authorize_post_allow(mock_firestore):
    response = client.post(
        "/auth/authorize",
        data={
            "client_id": "test-client",
            "redirect_uri": "https://example.com/callback",
            "scope": "mcp",
            "code_challenge": "challenge",
            "code_challenge_method": "S256",
            "uid": "user-123",
            "state": "state-123",
            "action": "allow"
        },
        follow_redirects=False
    )
    assert response.status_code == 303
    location = response.headers["location"]
    assert "https://example.com/callback" in location
    assert "code=" in location
    assert "state=state-123" in location
    
    # Check Firestore call to save auth code
    mock_firestore.collection.assert_any_call("authorization_codes")

def test_token_exchange(mock_firestore):
    # Mock client and code lookup
    mock_client_doc = MagicMock()
    mock_client_doc.exists = True
    mock_client_doc.to_dict.return_value = {"client_secret": "secret"}
    
    code_verifier = "some-verifier-string-that-is-long-enough"
    sha256_hash = hashlib.sha256(code_verifier.encode("ascii")).digest()
    code_challenge = base64.urlsafe_b64encode(sha256_hash).decode("ascii").rstrip("=")
    
    from datetime import datetime, UTC, timedelta
    mock_code_doc = MagicMock()
    mock_code_doc.exists = True
    mock_code_doc.to_dict.return_value = {
        "code": "test-code",
        "client_id": "test-client",
        "uid": "user-123",
        "redirect_uri": "https://example.com/callback",
        "scope": "mcp",
        "code_challenge": code_challenge,
        "code_challenge_method": "S256",
        "expires_at": (datetime.now(UTC) + timedelta(minutes=5)).isoformat()
    }
    
    def side_effect(collection):
        if collection == "oauth_clients":
            m = MagicMock()
            m.document().get.return_value = mock_client_doc
            return m
        if collection == "authorization_codes":
            m = MagicMock()
            m.document().get.return_value = mock_code_doc
            return m
        return MagicMock()
        
    mock_firestore.collection.side_effect = side_effect
    
    response = client.post(
        "/auth/token",
        data={
            "grant_type": "authorization_code",
            "client_id": "test-client",
            "client_secret": "secret",
            "code": "test-code",
            "code_verifier": code_verifier
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "Bearer"

def test_get_current_user_dependency(mock_firestore):
    # We need to mock the dependency lookup in tests
    from datetime import datetime, UTC, timedelta
    mock_token_doc = MagicMock()
    mock_token_doc.exists = True
    mock_token_doc.to_dict.return_value = {
        "access_token": "valid-token",
        "uid": "user-123",
        "client_id": "test-client",
        "scope": "mcp",
        "expires_at": (datetime.now(UTC) + timedelta(hours=1)).isoformat()
    }
    
    with patch("match_the_reel_mcp.auth.dependencies.get_firestore_client") as mock_dep_get:
        mock_dep_db = MagicMock()
        mock_dep_get.return_value = mock_dep_db
        mock_dep_db.collection().document().get.return_value = mock_token_doc
        
        # Test an endpoint that uses the dependency
        # For now we'll just test the dependency function directly
        from match_the_reel_mcp.auth.dependencies import get_current_user
        from fastapi.security import HTTPAuthorizationCredentials
        
        import asyncio
        token = HTTPAuthorizationCredentials(scheme="Bearer", credentials="valid-token")
        uid = asyncio.run(get_current_user(token))
        assert uid == "user-123"
