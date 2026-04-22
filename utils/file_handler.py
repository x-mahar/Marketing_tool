import json
import os
from typing import Any
from utils.logger import get_logger

logger = get_logger(__name__)


def read_json(path: str) -> dict:
    if not os.path.exists(path):
        logger.warning(f"File not found: {path}")
        return {}
    with open(path, "r") as f:
        return json.load(f)


def write_json(path: str, data: Any) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(data, f, indent=2)
    logger.info(f"Saved: {path}")


def read_text(path: str) -> str:
    if not os.path.exists(path):
        logger.warning(f"Knowledge file not found: {path}")
        return ""
    with open(path, "r") as f:
        return f.read()