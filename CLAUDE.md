# Multi-Agent LinkedIn Content Intelligence System

## What this project does
3-agent LangGraph pipeline: Research Agent → Drafting Agent → QualityCheck Agent
Input: topic string. Output: polished LinkedIn post.
LLM: Gemini 2.0 Flash. API: FastAPI. Containers: Docker.

## Run locally
pip install -r requirements.txt
cp .env.example .env        # add your GEMINI_API_KEY
uvicorn src.api.app:app --reload

## Run with Docker
docker-compose up --build

## Key files
src/agents/graph.py        → LangGraph StateGraph (compiled once, reused)
src/agents/nodes.py        → 3 agent node functions
src/agents/llm.py          → Gemini LLM initializer
src/api/app.py             → FastAPI: POST /generate, POST /generate/batch
src/prompts/templates.py   → Prompt templates for all 3 agents
src/schemas/state.py       → AgentState shared state schema
src/utils/logger.py        → Structured JSON logging per agent call
logs/pipeline.log          → Written at runtime

## DO NOT change
- Agent function names: research_agent, drafting_agent, quality_check_agent
- AgentState field names (referenced across all agents and API)
- Graph edge order: research → draft → quality_check → END
- LLM model name: gemini-2.0-flash

## Environment
GEMINI_API_KEY in .env file only. Never hardcode.

## Test commands
pytest tests/ -v
uvicorn src.api.app:app --reload

## Example curl
curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{"topic": "Why LangGraph beats vanilla LangChain", "audience": "AI engineers", "tone": "direct"}'

curl -X POST http://localhost:8000/generate/batch \
  -H "Content-Type: application/json" \
  -d '{"topics": ["LangGraph in production", "RAG pipelines"], "audience": "data engineers"}'
