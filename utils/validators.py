from utils.logger import get_logger

logger = get_logger(__name__)


def clean_domain(website: str) -> str:
    return (
        website
        .replace("https://", "")
        .replace("http://", "")
        .replace("www.", "")
        .strip("/")
        .split("/")[0]
    )


def is_valid_email(email: str) -> bool:
    return bool(email and "@" in email and "." in email.split("@")[-1])


def is_valid_company(company: dict) -> bool:
    return bool(company.get("company_name"))