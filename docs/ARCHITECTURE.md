# PREIS AI Architecture

## Stage 1 request flow

Browser -> FastAPI -> OpenAI Responses API -> response -> Browser.

Optional retrieval:
Browser -> FastAPI -> Responses API file_search -> OpenAI vector store -> retrieved passages -> GPT response.

Optional current-information workflow:
Browser -> FastAPI -> Responses API web_search tool -> answer.

## Hybrid architecture definition

- Hosted intelligence: GPT model through OpenAI API.
- Knowledge layer: retrieval over uploaded documents.
- Tool layer: web search now; domain-specific computation and integrations later.
- Local execution option: Python workers can be added for reproducible engineering calculations and private workloads.
- Cloud control plane: application, identity, database, logs, and deployment.

## Planned target architecture

Web client
  -> API gateway / FastAPI
      -> Auth & tenant isolation
      -> Agent orchestration
          -> GPT Responses API
          -> RAG retrieval (Postgres + pgvector)
          -> Engineering tools (Python sandbox/worker)
          -> Research tools (metadata, statistics)
          -> GitHub integration
      -> PostgreSQL (users, conversations, metadata)
      -> Object storage (original files)
      -> Observability & cost controls

## Trust boundaries

- Browser: untrusted.
- API server: validates identity, input, permissions, and quotas.
- Model output: untrusted until validated.
- Tools: least privilege; allowlist operations.
- GitHub writes, email sends, deployments, and data mutations require explicit authorization and audit logging.
