from config.settings import settings
from utils.logger import get_logger
from utils.file_handler import read_json, write_json
from utils.validators import clean_domain
from tools.search.buyer_finder import find_buyer
from tools.enrichment.email_finder import find_email

logger = get_logger(__name__)


def enrich_leads(leads_path: str = None) -> list[dict]:
    path = leads_path or settings.LEADS_FILE
    data = read_json(path)

    if not data:
        logger.error(f"leads.json not found at {path}")
        return []

    companies = data.get("companies", [])
    updated = 0

    for company in companies:
        if not company.get("is_target"):
            continue
        if company.get("buyer_name") and company.get("email"):
            continue

        name = company.get("company_name", "")
        website = company.get("website", "")

        logger.info(f"Enriching: {name}")

        if not company.get("buyer_name"):
            buyer = find_buyer(name, website)
            company["buyer_name"] = buyer.get("buyer_name")
            company["buyer_title"] = buyer.get("buyer_title")
            company["buyer_linkedin"] = buyer.get("buyer_linkedin")

        if company.get("buyer_name") and not company.get("email"):
            domain = clean_domain(website)
            company["email"] = find_email(company["buyer_name"], domain)

        updated += 1

    write_json(path, data)
    logger.info(f"Enrichment complete for {updated} companies")
    return companies