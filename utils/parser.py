import ast
import json
from utils.logger import get_logger

logger = get_logger(__name__)


def parse_list_from_text(text: str) -> list:
    """Extract a Python list from raw LLM output text."""
    text = str(text).strip()
    start = text.find("[")
    end = text.rfind("]") + 1

    if start == -1 or end <= start:
        logger.warning("No list found in LLM output")
        return []

    raw = text[start:end]

    # Try JSON first, then ast
    try:
        return json.loads(raw)
    except Exception:
        pass

    try:
        return ast.literal_eval(raw)
    except Exception as e:
        logger.error(f"Parse error: {e}")
        return []