import requests
from config.settings import settings
from utils.logger import get_logger

logger = get_logger(__name__)

YC_API = "https://api.ycombinator.com/v0.1/companies"

INDUSTRY_MAP = {
    "finance": "Fintech",
    "fintech": "Fintech",
    "retail": "Retail",
    "technology": "B2B",
    "ai": "Artificial Intelligence",
    "saas": "B2B SaaS",
}


def scrape_companies(query: str, num_results: int = 15) -> list[dict]:
    headers = {
        "User-Agent": "Mozilla/5.0",
        "Accept": "application/json"
    }

    industry_tag = "Fintech"
    for key, val in INDUSTRY_MAP.items():
        if key in query.lower():
            industry_tag = val
            break

    results = []
    seen = set()
    page = 1

    try:
        while len(results) < num_results:
            url = f"{YC_API}?industry={industry_tag}&count=50&page={page}"
            response = requests.get(url, headers=headers, timeout=10)

            if response.status_code != 200:
                logger.error(f"YC API error: {response.status_code}")
                break

            companies = response.json().get("companies", [])
            if not companies:
                break

            for company in companies:
                if len(results) >= num_results:
                    break

                name = company.get("name", "")
                status = company.get("status", "")
                regions = company.get("regions", [])
                team_size = company.get("teamSize", 0)

                if status != "Active":
                    continue
                if "United States of America" not in regions:
                    continue
                if not team_size or team_size < 10:
                    continue
                if not name or name in seen:
                    continue

                seen.add(name)
                locations = company.get("locations", [])
                results.append({
                    "company_name": name,
                    "website": company.get("website", ""),
                    "one_liner": company.get("oneLiner", ""),
                    "team_size": team_size,
                    "industries": company.get("industries", []),
                    "location": locations[0] if locations else "United States",
                })

            page += 1

    except Exception as e:
        logger.error(f"YC scraper exception: {e}")

    logger.info(f"Found {len(results)} companies for query: {query}")
    return results