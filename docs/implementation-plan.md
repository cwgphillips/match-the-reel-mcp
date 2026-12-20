# Implementation Plan - match-the-reel-mcp

## Staged Implementation

### Stage 1: Bootstrap Rules, Docs, Project Scaffolding & Base Server
- [x] Inspect reference files in `match-the-reel`.
- [x] Create adapted docs (`.clinerules`, `.clineignore`, `docs/`).
- [ ] Initialise Python 3.11 project with `uv`.
- [ ] Build minimal FastAPI app with `/health`.
- [ ] Add unit tests.

### Stage 2: OAuth 2.1 + PKCE + DCR Implementation
- [ ] Implement OAuth 2.1 discovery metadata.
- [ ] Implement Dynamic Client Registration.
- [ ] Implement Authorisation & Consent Handoff logic.
- [ ] Implement Token & Revocation endpoints.
- [ ] Implement Bearer Auth Middleware.
- [ ] Comprehensive OAuth tests.

### Stage 3: Streamable HTTP MCP Endpoint & User-Scoped Tools
- [ ] Mount MCP Streamable HTTP endpoint at `/mcp`.
- [ ] Implement User-Scoped Firestore tool handlers.
- [ ] Define Pydantic models for movie data.
- [ ] Integration tests for authenticated MCP access.

### Stage 4: Deployment Packaging & CI/CD
- [ ] Production multi-stage Dockerfile.
- [ ] Cloud Run deployment documentation.
- [ ] GitHub Actions workflow.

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
