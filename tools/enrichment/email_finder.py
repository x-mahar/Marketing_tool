import requests
from config.settings import settings
from utils.logger import get_logger
from utils.validators import clean_domain

logger = get_logger(__name__)


def find_email(buyer_name: str, domain: str) -> str | None:
    if not buyer_name or not domain:
        return None

    domain = clean_domain(domain)
    parts = buyer_name.strip().split()
    if len(parts) < 2:
        return None

    first_name = parts[0]
    last_name = parts[-1]

    logger.info(f"Hunter: finding email for {buyer_name} at {domain}")

    try:
        response = requests.get(
            "https://api.hunter.io/v2/email-finder",
            params={
                "domain": domain,
                "first_name": first_name,
                "last_name": last_name,
                "api_key": settings.HUNTER_API_KEY,
            },
            timeout=10
        )
        data = response.json()

        if response.status_code == 200:
            email = data.get("data", {}).get("email")
            score = data.get("data", {}).get("score", 0)
            if email:
                logger.info(f"Hunter: found {email} (confidence: {score}%)")
                return email
            logger.warning("Hunter: no email found")
        else:
            error = data.get("errors", [{}])[0].get("details", "Unknown")
            logger.error(f"Hunter error: {error}")

    except Exception as e:
        logger.error(f"Hunter exception: {e}")

    return None