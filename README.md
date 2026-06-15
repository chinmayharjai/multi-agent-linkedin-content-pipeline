# Multi-Agent LinkedIn Content Intelligence System

Turn a single topic into a polished, publish-ready LinkedIn post using three specialised AI agents that coordinate through a [LangGraph](https://github.com/langchain-ai/langgraph) shared-state pipeline, served over a FastAPI HTTP API and containerised with Docker.

---

## Architecture

```
                ┌──────────────────────────────────────────────┐
   topic ─────► │              FastAPI  (src/api/app.py)         │
                │     POST /generate   •   POST /generate/batch  │
                └───────────────────────┬──────────────────────-┘
                                        │  pipeline.invoke(state)
                                        ▼
        ┌────────────────────── LangGraph StateGraph ──────────────────────┐
        │   (src/agents/graph.py — compiled once, reused per request)       │
        │                                                                   │
        │   ┌───────────────┐    ┌───────────────┐    ┌──────────────────┐  │
        │   │ research_agent│──► │ drafting_agent│──► │quality_check_agent│ ──► END
        │   └───────┬───────┘    └───────┬───────┘    └─────────┬────────┘  │
        │           │                    │                      │           │
        └───────────┼────────────────────┼──────────────────────┼──────────┘
                    ▼                    ▼                      ▼
              research_notes         draft_post        final_post / approved
                    │                    │                      │
                    └────────── shared state dict ──────────────┘
                                        │
                                        ▼
                          Gemini 2.0 Flash (langchain-google-genai)
                                        │
                                        ▼
                       Structured JSON logs → logs/pipeline.log
```

**Three agents, one shared state:**

| Agent | Role | Reads | Writes |
|-------|------|-------|--------|
| `research_agent` | Gathers sharp, credible insights on the topic | `topic`, `audience` | `research_notes` |
| `drafting_agent` | Writes a compelling LinkedIn post from the notes | `research_notes`, `tone`, `audience` | `draft_post` |
| `quality_check_agent` | Reviews against 5 criteria, approves or rewrites | `draft_post`, `tone` | `final_post`, `approved`, `quality_feedback` |

Every agent call is timed and logged as a single JSON line to `logs/pipeline.log`.

---

## Tech stack

- **Agent orchestration:** LangGraph 0.4.x
- **LLM:** Gemini 2.0 Flash via `langchain-google-genai`
- **LLM framework:** LangChain
- **API:** FastAPI + Uvicorn
- **Validation:** Pydantic v2
- **Logging:** Python `logging` with a JSON formatter
- **Container:** Docker + docker-compose
- **Testing:** pytest
- **Python:** 3.11

---

## Quickstart (local, under 5 minutes)

```bash
# 1. Clone and enter the project
git clone <your-repo-url>
cd multi-agent-linkedin

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure your API key
cp .env.example .env
#   then edit .env and set GEMINI_API_KEY=<your key>
#   Get a free key at https://aistudio.google.com/app/apikey

# 4. Run the API
uvicorn src.api.app:app --reload
```

The server starts on **http://localhost:8000**. Interactive Swagger docs are at **http://localhost:8000/docs**.

> On Windows PowerShell, use `copy .env.example .env` instead of `cp`.

---

## Run with Docker

```bash
cp .env.example .env        # add your GEMINI_API_KEY
docker-compose up --build
```

Same endpoints on port 8000. Logs are mounted to `./logs` on the host.

---

## API

### `GET /`
Health/status endpoint listing available routes.

### `POST /generate`
Generate a single LinkedIn post.

**Request body**

| Field | Type | Required | Default |
|-------|------|----------|---------|
| `topic` | string | yes | — |
| `audience` | string | no | `"tech professionals"` |
| `tone` | string | no | `"insightful and professional"` |

**Response**: `topic`, `research_notes`, `draft_post`, `final_post`, `quality_feedback`, `approved`.

### `POST /generate/batch`
Generate multiple posts concurrently. Same fields as above, but `topics` is a list of strings. Returns a list of responses.

---

## Example curl

Single post:

```bash
curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{"topic": "Why LangGraph beats vanilla LangChain", "audience": "AI engineers", "tone": "direct"}'
```

Batch (runs concurrently):

```bash
curl -X POST http://localhost:8000/generate/batch \
  -H "Content-Type: application/json" \
  -d '{"topics": ["LangGraph in production", "RAG pipelines"], "audience": "data engineers"}'
```

---

## Project structure

```
multi-agent-linkedin/
├── src/
│   ├── agents/
│   │   ├── graph.py        # LangGraph StateGraph (compiled once, reused)
│   │   ├── nodes.py        # 3 agent node functions
│   │   └── llm.py          # Gemini LLM initializer
│   ├── api/
│   │   └── app.py          # FastAPI app: /generate, /generate/batch
│   ├── prompts/
│   │   └── templates.py    # Prompt templates for all 3 agents
│   ├── schemas/
│   │   └── state.py        # AgentState shared-state schema
│   └── utils/
│       └── logger.py       # Structured JSON logging per agent call
├── logs/                   # pipeline.log written at runtime
├── tests/
│   └── test_pipeline.py
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── CLAUDE.md
```

---

## Testing

```bash
pytest tests/ -v
```

The test runs the full Research → Draft → QualityCheck pipeline end to end and asserts that every stage produced output. It makes real Gemini API calls, so a valid `GEMINI_API_KEY` must be set in `.env` (or the environment) before running.

---

## Logging

Each agent call appends one JSON line to `logs/pipeline.log`, for example:

```json
{"timestamp": "2026-06-15T12:00:00.000000+00:00", "agent": "research_agent", "input_chars": 612, "output_chars": 884, "duration_seconds": 1.732}
{"timestamp": "2026-06-15T12:00:02.000000+00:00", "agent": "drafting_agent", "input_chars": 1180, "output_chars": 1402, "duration_seconds": 1.940}
{"timestamp": "2026-06-15T12:00:04.000000+00:00", "agent": "quality_check_agent", "input_chars": 1530, "output_chars": 1620, "duration_seconds": 2.110, "approved": true}
```

A single `/generate` request produces exactly three log lines — one per agent.

---

## Environment

- `GEMINI_API_KEY` — your Gemini API key. Set it in `.env` only; it is never hardcoded.

---

## License

MIT
