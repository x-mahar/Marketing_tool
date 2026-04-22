from utils.logger import get_logger

logger = get_logger(__name__)


def build_score_map(scored_list: list) -> dict:
    """Convert a list of scored dicts to a lookup by company_name."""
    return {item["company_name"]: item for item in scored_list if "company_name" in item}


def filter_by_score(companies: list, min_score: int) -> list:
    return [c for c in companies if (c.get("score") or 0) >= min_score]


def has_buyer(company: dict) -> bool:
    return bool(company.get("buyer_name"))


def has_email(company: dict) -> bool:
    return bool(company.get("email"))