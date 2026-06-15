import time
from src.agents.llm import get_llm
from src.prompts.templates import RESEARCH_PROMPT, DRAFTING_PROMPT, QUALITY_CHECK_PROMPT
from src.utils.logger import log_agent_call


def research_agent(state: dict) -> dict:
    """Agent 1: Researches the topic and produces structured notes."""
    llm = get_llm()
    prompt = RESEARCH_PROMPT.format(
        topic=state["topic"],
        audience=state.get("audience", "tech professionals"),
    )
    start = time.time()
    response = llm.invoke(prompt)
    duration = time.time() - start

    output = response.content
    log_agent_call("research_agent", prompt, output, duration)
    state["research_notes"] = output
    return state


def drafting_agent(state: dict) -> dict:
    """Agent 2: Drafts a LinkedIn post from research notes."""
    llm = get_llm()
    prompt = DRAFTING_PROMPT.format(
        tone=state.get("tone", "insightful and professional"),
        audience=state.get("audience", "tech professionals"),
        research_notes=state["research_notes"],
    )
    start = time.time()
    response = llm.invoke(prompt)
    duration = time.time() - start

    output = response.content
    log_agent_call("drafting_agent", prompt, output, duration)
    state["draft_post"] = output
    return state


def quality_check_agent(state: dict) -> dict:
    """Agent 3: Reviews and improves the draft. Sets approved flag."""
    llm = get_llm()
    prompt = QUALITY_CHECK_PROMPT.format(
        tone=state.get("tone", "insightful and professional"),
        draft_post=state["draft_post"],
    )
    start = time.time()
    response = llm.invoke(prompt)
    duration = time.time() - start

    raw = response.content
    approved = False
    feedback = ""
    final_post = state["draft_post"]

    for line in raw.split("\n"):
        if line.strip().lower().startswith("approved:"):
            approved = "yes" in line.split(":", 1)[-1].lower()
            break

    if "FEEDBACK:" in raw:
        feedback_section = raw.split("FEEDBACK:")[-1]
        feedback = feedback_section.split("FINAL_POST:")[0].strip()

    if "FINAL_POST:" in raw:
        final_post = raw.split("FINAL_POST:")[-1].strip()

    log_agent_call(
        "quality_check_agent", prompt, raw, duration,
        extra={"approved": approved}
    )

    state["approved"] = approved
    state["quality_feedback"] = feedback
    state["final_post"] = final_post
    return state
