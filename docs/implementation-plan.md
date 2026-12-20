# Implementation Plan - match-the-reel-mcp

## Staged Implementation

### Stage 1: Bootstrap Rules, Docs, Project Scaffolding & Base Server
- [x] Inspect reference files in `match-the-reel`.
- [x] Create adapted docs (`.clinerules`, `.clineignore`, `docs/`).
- [x] Initialise Python 3.11 project with `uv`.
- [x] Build minimal FastAPI app with `/health`.
- [x] Add unit tests.

### Stage 2: OAuth 2.1 + PKCE + DCR Implementation
- [x] Implement OAuth 2.1 discovery metadata.
- [x] Implement Dynamic Client Registration.
- [x] Implement Authorisation & Consent Handoff logic.
- [x] Implement Token & Revocation endpoints.
- [x] Implement Bearer Auth Middleware.
- [x] Comprehensive OAuth tests.

### Stage 3: Streamable HTTP MCP Endpoint & User-Scoped Tools
- [x] Mount MCP Streamable HTTP endpoint at `/mcp`.
- [x] Implement User-Scoped Firestore tool handlers.
- [x] Define Pydantic models for movie data.
- [x] Integration tests for authenticated MCP access.

### Stage 4: Deployment Packaging & CI/CD
- [x] Production multi-stage Dockerfile.
- [x] Cloud Run deployment documentation.
- [x] GitHub Actions workflow.

### Stage 5: SPA Consent & Firestore Rules Handoff Guide
- [ ] `docs/spa-integration.md` with Firestore rules and React component.

## Technical Stack
- Python 3.11
- `uv` for dependency management
- FastAPI + Uvicorn
- `mcp` Python SDK
- `pydantic` v2 + `pydantic-settings`
- `firebase-admin`
- `pytest` + `httpx` for testing
