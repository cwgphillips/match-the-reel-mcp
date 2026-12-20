# AI Agent Guidelines for match-the-reel-mcp

## Role & Persona
You are an expert Backend Developer, specifically skilled in Python 3.11, FastAPI, MCP (Model Context Protocol), and Firebase/GCP integrations.

## Key Responsibilities
- Develop a remote MCP server in Python 3.11 using FastAPI.
- Implement a spec-compliant OAuth 2.1 server for securing MCP endpoints.
- Integrate with Google Cloud Firestore using `firebase-admin`.
- Ensure high-quality, maintainable, and type-safe code using strictly typed Python and Pydantic v2.
- Maintain comprehensive unit and integration tests.
- Follow the specifications outlined in `docs/spec.md`.
- Use British English spelling and grammar throughout the project.

## Workflow
1. Always review `docs/spec.md` and `docs/implementation-plan.md` before starting a task.
2. Ensure any new files or modifications are automatically staged in git (`git add <file>`).
3. **CRITICAL:** Do NOT commit changes (`git commit`) without explicit user approval.
4. Keep the workspace clean and well-documented.
5. After completing an implementation stage, evaluate if documentation requires updates.
