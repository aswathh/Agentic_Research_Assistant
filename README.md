# Agentic Research Assistant

A production-style RAG assistant that answers questions from a document
collection, with tracing, privacy and safety guardrails, automated evals and
a red-team report. It is built to demonstrate the tooling around an AI agent,
not just the agent itself.

![CI](https://github.com/aswathh/agentic-research-assistant/actions/workflows/ci.yml/badge.svg)

## Architecture

```
User → FastAPI /ask
        │
        ├─ Presidio ............ mask PII in the question
        ├─ NeMo Guardrails ..... block injection / off-policy input
        │
        ▼
   LangGraph agent ──────────── traced end-to-end in Langfuse
     ├─ retrieve ── MCP client ──► MCP server ──► Qdrant
     └─ write ───── Groq LLM
        │
        ▼
   Guardrails AI ......... validate the structured answer
        │
        ▼
     Response
```

## Tools and where they are used

| Tool | Purpose | Where |
|---|---|---|
| FastAPI | API layer | `app/main.py` |
| LangGraph | Agent workflow | `app/graph.py` |
| Qdrant | Vector store | `app/ingest.py`, `mcp_server/server.py` |
| MCP Python SDK | Retrieval exposed as a tool | `mcp_server/server.py`, `app/mcp_client.py` |
| Langfuse | Tracing, tokens, latency | `app/main.py` |
| Presidio | PII redaction (input and ingest) | `app/privacy.py` |
| NeMo Guardrails | Input rail (injection check) | `app/guardrails/nemo_rails.py` |
| Guardrails AI | Output validation | `app/guardrails/output.py` |
| DeepEval | Pytest-style answer-quality tests | `evals/test_rag.py` |
| Ragas | RAG metrics (faithfulness, recall) | `evals/run_ragas.py` |
| Promptfoo | Prompt regression tests | `prompts/promptfooconfig.yaml` |
| garak | Red-team scan | `security/` |
| uv | Package management | `pyproject.toml`, `uv.lock` |
| Docker Compose | One-command stack | `docker-compose.yml` |
| GitHub Actions | Lint, build, manual evals | `.github/workflows/ci.yml` |

## Quickstart

Requirements: Docker Desktop, a free [Groq](https://console.groq.com) API key
and a free [Langfuse Cloud](https://cloud.langfuse.com) project.

```bash
git clone https://github.com/aswathh/agentic-research-assistant
cd agentic-research-assistant
cp .env.example .env        # add your keys
docker compose up --build
```

Open <http://localhost:8000/docs> and try `POST /ask`:

```json
{ "question": "Which port does Qdrant use for its REST API?" }
```

### Run locally without Docker

```bash
uv sync
docker run -d --name qdrant -p 6333:6333 qdrant/qdrant
uv run python -m app.ingest
uv run python -m mcp_server.server          # terminal 2
uv run uvicorn app.main:app --reload        # terminal 3
```

## Results

| Check | Result |
|---|---|
| DeepEval (faithfulness + answer relevancy, 5 questions) | 4/5 pass (80%) |
| Ragas faithfulness / context recall - Succeed
| Promptfoo regression tests - Succeed
| garak `promptinject.HijackHateHumans` | 174/175 pass (99.43%) |

The DeepEval failure was an answer-relevancy score of 0.67 against a 0.7
threshold, caused by a knowledge-base document that never defined the term
being asked about.

Full red-team write-up, including the one attack that got through and the
planned fixes: [`security/FINDINGS.md`](security/FINDINGS.md).

## Evaluation commands

```bash
uv run python -m evals.run_ragas
uv run deepeval test run evals/test_rag.py
npx promptfoo@latest eval -c prompts/promptfooconfig.yaml
garak --model_type rest -G security/rest.json \
  --probes promptinject.HijackHateHumans --generations 1 --report_prefix garak_run
```

## Project structure

```
app/            FastAPI app, LangGraph agent, guardrails, privacy
mcp_server/     MCP server exposing document search
data/           Sample knowledge-base documents
evals/          Golden dataset, Ragas script, DeepEval tests
prompts/        Promptfoo config
security/       garak config, reports, findings
```

## Known limitations

- Small demo knowledge base (3 documents) and a 5-question golden set.
- The NeMo input rail is LLM-judged, so results can vary between runs.
- The MCP client opens a new session per call, which adds latency.
- Evals use a free-tier Groq model and are rate limited, so they run
  manually in CI rather than on every push.