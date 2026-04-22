from datetime import datetime
from config.settings import settings
from config.constants import LeadStatus, LeadTier
from utils.logger import get_logger
from utils.file_handler import read_json, write_json
from utils.parser import parse_list_from_text

logger = get_logger(__name__)


def save_discovered_companies(result, industry: str, location: str) -> list[dict]:
    companies_raw = parse_list_from_text(str(result))
    companies = []

    for item in companies_raw:
        if not isinstance(item, dict) or "company_name" not in item:
            continue
        companies.append({
            "company_name": item.get("company_name", ""),
            "website": item.get("website", ""),
            "what_they_do": item.get("what_they_do", ""),
            "industry": item.get("industry", ""),
            "estimated_size": item.get("estimated_size", ""),
            "location": item.get("location", ""),
            "is_target": item.get("is_target", False),
            "status": LeadStatus.DISCOVERED,
            "email": None,
            "score": None,
        })

    output = {
        "run_info": {
            "industry": industry,
            "location": location,
            "total_found": len(companies),
            "run_at": datetime.utcnow().isoformat(),
        },
        "companies": companies,
    }

    write_json(settings.LEADS_FILE, output)
    logger.info(f"Saved {len(companies)} companies to {settings.LEADS_FILE}")
    return companies


def save_qualification_results(result) -> tuple[list, list, list]:
    qualified_raw = parse_list_from_text(str(result))

    data = read_json(settings.LEADS_FILE)
    companies = data.get("companies", [])

    score_map = {
        item["company_name"]: item
        for item in qualified_raw
        if isinstance(item, dict) and "company_name" in item
    }

    tier1, tier2, tier3 = [], [], []

    for company in companies:
        name = company.get("company_name", "")
        scored = score_map.get(name)
        if not scored:
            continue

        company["score"] = scored.get("score")
        company["score_reason"] = scored.get("score_reason")
        company["pain_point"] = scored.get("pain_point")
        company["a2r_service"] = scored.get("a2r_service")
        company["value_proposition"] = scored.get("value_proposition")
        company["status"] = LeadStatus.QUALIFIED

        score = company["score"] or 0
        if score >= settings.TIER1_SCORE_THRESHOLD:
            company["tier"] = LeadTier.TIER1
            tier1.append(company)
        elif score >= settings.TIER2_SCORE_THRESHOLD:
            company["tier"] = LeadTier.TIER2
            tier2.append(company)
        else:
            company["tier"] = LeadTier.TIER3
            tier3.append(company)

    write_json(settings.LEADS_FILE, data)
    logger.info(f"Qualification done — T1:{len(tier1)} T2:{len(tier2)} T3:{len(tier3)}")
    return tier1, tier2, tier3


def get_enriched_emails_count() -> int:
    data = read_json(settings.LEADS_FILE)
    return sum(1 for c in data.get("companies", []) if c.get("email"))


def get_target_companies() -> list[dict]:
    data = read_json(settings.LEADS_FILE)
    return [c for c in data.get("companies", []) if c.get("is_target")]