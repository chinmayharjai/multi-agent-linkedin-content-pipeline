import pytest
from src.agents.graph import pipeline


def test_pipeline_returns_final_post():
    initial_state = {
        "topic": "Why every data engineer should learn LangGraph",
        "audience": "data engineers",
        "tone": "direct and practical",
        "research_notes": None,
        "draft_post": None,
        "final_post": None,
        "quality_feedback": None,
        "approved": None,
    }
    result = pipeline.invoke(initial_state)

    assert result["research_notes"] is not None and len(result["research_notes"]) > 50
    assert result["draft_post"] is not None and len(result["draft_post"]) > 50
    assert result["final_post"] is not None and len(result["final_post"]) > 50
    assert isinstance(result["approved"], bool)
    assert result["quality_feedback"] is not None
