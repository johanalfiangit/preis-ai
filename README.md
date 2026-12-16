# PREIS AI — Personal Research & Engineering Intelligence System

PREIS AI is a cloud-first AI workspace for research, industrial engineering, academic development, management analysis, and software development.

## MVP Stage 1

- FastAPI backend and responsive web chat interface.
- Domain routing: Core, Research, Engineering, Academic, Management, Developer.
- OpenAI Responses API integration.
- Optional web search and OpenAI-hosted file search.
- Document upload for PDF, TXT, Markdown, DOCX, and PPTX.
- Health/config endpoints and initial automated tests.

This is an early single-user prototype. It is **not production-ready for public users**: authentication, authorization, multi-tenant isolation, persistent conversation storage, rate limiting, quotas, audit logging, malware scanning, and privacy controls must be implemented before public use with sensitive or personal data.

## Quick start

Requirements: Python 3.11+ and an OpenAI API project with API billing enabled.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Set `OPENAI_API_KEY` in your local `.env` file. Never commit this file or put secrets in browser code.

Check `OPENAI_MODEL` against models enabled for your API project, then run:

```bash
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000

## Knowledge base

Upload a document through the dashboard. The first upload creates an OpenAI vector store when `OPENAI_VECTOR_STORE_ID` is empty. Copy the returned ID and persist it in the deployment environment as `OPENAI_VECTOR_STORE_ID`. Wait for indexing to complete before relying on search results.

## Deploy on Render

1. Connect this public repository to Render.
2. Select **New > Blueprint**. Render will read `render.yaml`.
3. Set `OPENAI_API_KEY` in the Render service environment settings; do not add it to Git.
4. Deploy and verify `/health`.
5. Upload a knowledge document and save the returned vector store ID in Render environment variables.

The Blueprint starts on the free plan for initial validation. Free web services can spin down after inactivity; choose a paid instance for continuous production use.

## API

- `GET /` — web interface
- `GET /health` — health check
- `GET /api/config` — frontend configuration
- `POST /api/chat` — assistant request
- `POST /api/knowledge/upload` — knowledge document ingestion

## Architecture and roadmap

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) and [docs/ROADMAP.md](docs/ROADMAP.md).

## Security notes

- API keys stay in server-side environment variables.
- Do not upload confidential, personal, regulated, or institutionally restricted data to this prototype.
- Treat model outputs and uploaded files as untrusted input.
- Add authentication, tenant isolation, access controls, usage limits, monitoring, backup, and deletion workflows before broader access.

## License

MIT. See [LICENSE](LICENSE).
