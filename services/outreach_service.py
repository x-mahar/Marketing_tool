from config.settings import settings
from config.constants import LeadStatus
from utils.logger import get_logger
from utils.file_handler import read_json, write_json
from utils.parser import parse_list_from_text

logger = get_logger(__name__)


def save_outreach_drafts(result) -> list[dict]:
    drafts_raw = parse_list_from_text(str(result))
    drafts = []

    for item in drafts_raw:
        if not isinstance(item, dict) or "company_name" not in item:
            continue
        drafts.append({
            "company_name": item.get("company_name", ""),
            "buyer_name": item.get("buyer_name", ""),
            "buyer_email": item.get("buyer_email"),
            "subject": item.get("subject", ""),
            "body": item.get("body", ""),
            "status": None,
        })

    output = {
        "total": len(drafts),
        "drafts": drafts,
    }

    write_json(settings.OUTREACH_FILE, output)
    logger.info(f"Saved {len(drafts)} email drafts")
    return drafts


def save_tier_queues(tier2: list, tier3: list) -> None:
    write_json(settings.NURTURE_FILE, {
        "total": len(tier2),
        "leads": tier2,
    })
    write_json(settings.WATCHLIST_FILE, {
        "total": len(tier3),
        "leads": tier3,
    })
    logger.info(f"Saved nurture queue ({len(tier2)}) and watchlist ({len(tier3)})")