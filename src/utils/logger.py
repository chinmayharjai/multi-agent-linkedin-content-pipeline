import json
import logging
import os
from datetime import datetime, timezone

os.makedirs("logs", exist_ok=True)

logger = logging.getLogger("pipeline")
logger.setLevel(logging.INFO)

if not logger.handlers:
    handler = logging.FileHandler("logs/pipeline.log")
    handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(handler)

    console = logging.StreamHandler()
    console.setFormatter(logging.Formatter("[%(levelname)s] %(message)s"))
    logger.addHandler(console)


def log_agent_call(
    agent_name: str,
    input_text: str,
    output_text: str,
    duration_seconds: float,
    extra: dict = None,
) -> None:
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "agent": agent_name,
        "input_chars": len(input_text),
        "output_chars": len(output_text),
        "duration_seconds": round(duration_seconds, 3),
    }
    if extra:
        entry.update(extra)
    logger.info(json.dumps(entry))
