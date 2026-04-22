from config.settings import settings
from utils.logger import get_logger
from utils.file_handler import read_json

logger = get_logger(__name__)


def get_tier1_leads() -> list[dict]:
    data = read_json(settings.LEADS_FILE)
    return [
        c for c in data.get("companies", [])
        if (c.get("score") or 0) >= settings.TIER1_SCORE_THRESHOLD
    ]


def get_tier2_leads() -> list[dict]:
    data = read_json(settings.LEADS_FILE)
    return [
        c for c in data.get("companies", [])
        if settings.TIER2_SCORE_THRESHOLD
        <= (c.get("score") or 0)
        < settings.TIER1_SCORE_THRESHOLD
    ]


def get_tier3_leads() -> list[dict]:
    data = read_json(settings.LEADS_FILE)
    return [
        c for c in data.get("companies", [])
        if (c.get("score") or 0) < settings.TIER2_SCORE_THRESHOLD
        and c.get("score") is not None
    ]