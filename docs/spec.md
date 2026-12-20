# match-the-reel-mcp Specification

## Overview
`match-the-reel-mcp` is a standalone, remote Model Context Protocol (MCP) server that provides AI tools and resources for the `match-the-reel` application. It allows AI models to interact with user-specific data stored in Firestore, such as their movie lists and preferences.

## System Architecture
The server is built with Python 3.11 and FastAPI. It is designed to be deployed as a containerised service on Google Cloud Run.

### Components:
- **FastAPI Application:** Handles HTTP requests, including health checks, OAuth flows, and MCP transport.
- **OAuth 2.1 Server:** Manages client registration, authorisation, and token issuance/validation.
- **MCP Streamable HTTP Transport:** Provides the `/mcp` endpoint for MCP-compliant communication.
- **Firestore Service:** Interacts with Google Cloud Firestore to persist OAuth data and access user application data.

## OAuth 2.1 Sequence Flow
1. **Authorisation Request:** Client redirects user to `/oauth/authorize` with PKCE challenge.
2. **Consent Handoff:** Server redirects to SPA `/oauth/consent`.
3. **Approval:** SPA calls `/oauth/approve` with Firebase ID Token.
4. **Code Issuance:** Server returns auth code to Client's redirect URI.
5. **Token Exchange:** Client calls `/oauth/token` with auth code and PKCE verifier.
6. **MCP Access:** Client uses Access Token to call `/mcp`.

## Data Schema (Firestore)
- **`oauthClients`**: Metadata for registered OAuth clients.
- **`oauthCodes`**: Short-lived authorisation codes (hashed).
- **`oauthTokens`**: Access and refresh tokens (hashed).
- **`users/{userId}`**: App-specific user data (My List, Preferences).

## Security Model
- **OAuth 2.1 + PKCE**: Ensures secure authorisation without long-lived client secrets where possible.
- **Strict User Scoping**: All Firestore queries in MCP tool handlers are strictly scoped to the `uid` extracted from the validated Bearer token.
- **Environment Secrets:** Sensitive configuration (Firebase keys, etc.) is managed via environment variables/Secret Manager.

## Cloud Run Deployment
- Deployed to `europe-west2`.
- Uses Application Default Credentials (ADC) for Firebase access.
- Containerised using a multi-stage Dockerfile with `uv`.
