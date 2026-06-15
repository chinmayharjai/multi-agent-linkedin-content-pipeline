from typing import Optional
from pydantic import BaseModel


class AgentState(BaseModel):
    """Shared state passed between all agents in the LangGraph pipeline."""
    topic: str
    audience: Optional[str] = "tech professionals"
    tone: Optional[str] = "insightful and professional"

    # Written progressively by each agent
    research_notes: Optional[str] = None
    draft_post: Optional[str] = None
    final_post: Optional[str] = None
    quality_feedback: Optional[str] = None
    approved: Optional[bool] = None
