from ddgs import DDGS
from utils.logger import get_logger

logger = get_logger(__name__)

BUYER_TITLES = [
    "CTO",
    "VP Engineering",
    "Head of Data",
    "Chief Digital Officer",
    "VP Applications",
]


def find_buyer(company_name: str, website: str = "") -> dict:
    result = {
        "company_name": company_name,
        "buyer_name": None,
        "buyer_title": None,
        "buyer_linkedin": None,
    }

    try:
        with DDGS() as ddgs:
            for title in BUYER_TITLES:
                query = f"{company_name} {title} site:linkedin.com/in"
                search_results = ddgs.text(query, max_results=3)

                for r in search_results:
                    url = r.get("href", "")
                    title_text = r.get("title", "")

                    if "linkedin.com/in" not in url:
                        continue

                    parts = title_text.split(" - ")
                    if not parts:
                        continue

                    name = parts[0].strip()
                    skip_words = ["|", "LinkedIn", "Inc", "LLC", "Ltd", "–", "—"]
                    if any(x in name for x in skip_words):
                        continue

                    result["buyer_name"] = name
                    result["buyer_title"] = title
                    result["buyer_linkedin"] = url
                    logger.info(f"Found buyer: {name} ({title}) at {company_name}")
                    return result

    except Exception as e:
        logger.error(f"Buyer finder error for {company_name}: {e}")

    logger.warning(f"No buyer found for {company_name}")
    return result