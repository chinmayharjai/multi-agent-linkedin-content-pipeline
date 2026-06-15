import asyncio
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from src.agents.graph import pipeline

app = FastAPI(
    title="Multi-Agent LinkedIn Content Intelligence System",
    description="3-agent LangGraph pipeline: Research → Draft → QualityCheck. Powered by Gemini 2.0 Flash.",
    version="1.0.0",
)


class GenerateRequest(BaseModel):
    topic: str
    audience: Optional[str] = "tech professionals"
    tone: Optional[str] = "insightful and professional"


class BatchGenerateRequest(BaseModel):
    topics: List[str]
    audience: Optional[str] = "tech professionals"
    tone: Optional[str] = "insightful and professional"


class GenerateResponse(BaseModel):
    topic: str
    research_notes: str
    draft_post: str
    final_post: str
    quality_feedback: str
    approved: bool


@app.get("/")
def root():
    return {
        "status": "running",
        "endpoints": {
            "single": "POST /generate",
            "batch": "POST /generate/batch",
            "docs": "GET /docs"
        }
    }


@app.post("/generate", response_model=GenerateResponse)
async def generate_post(request: GenerateRequest):
    try:
        initial_state = {
            "topic": request.topic,
            "audience": request.audience,
            "tone": request.tone,
            "research_notes": None,
            "draft_post": None,
            "final_post": None,
            "quality_feedback": None,
            "approved": None,
        }
        result = await asyncio.to_thread(pipeline.invoke, initial_state)
        return GenerateResponse(
            topic=result["topic"],
            research_notes=result["research_notes"] or "",
            draft_post=result["draft_post"] or "",
            final_post=result["final_post"] or "",
            quality_feedback=result["quality_feedback"] or "",
            approved=result["approved"] or False,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/generate/batch", response_model=List[GenerateResponse])
async def generate_batch(request: BatchGenerateRequest):
    async def run_one(topic: str) -> GenerateResponse:
        initial_state = {
            "topic": topic,
            "audience": request.audience,
            "tone": request.tone,
            "research_notes": None,
            "draft_post": None,
            "final_post": None,
            "quality_feedback": None,
            "approved": None,
        }
        result = await asyncio.to_thread(pipeline.invoke, initial_state)
        return GenerateResponse(
            topic=result["topic"],
            research_notes=result["research_notes"] or "",
            draft_post=result["draft_post"] or "",
            final_post=result["final_post"] or "",
            quality_feedback=result["quality_feedback"] or "",
            approved=result["approved"] or False,
        )

    try:
        results = await asyncio.gather(*[run_one(t) for t in request.topics])
        return list(results)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
