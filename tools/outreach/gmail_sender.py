import requests
from config.settings import settings
from utils.logger import get_logger
from utils.file_handler import read_json

logger = get_logger(__name__)


def _mcp_url() -> str:
    return f"{settings.MCP_SERVER_URL.rstrip('/')}/mcp"


def send_single_email(
    to_email: str,
    to_name: str,
    subject: str,
    body: str
) -> bool:
    try:
        response = requests.post(
            f"{_mcp_url()}?api_token={settings.MCP_API_TOKEN}",
            json={
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "send_email",
                    "arguments": {
                        "to_email": to_email,
                        "to_name": to_name,
                        "subject": subject,
                        "text_content": body,
                    }
                }
            },
            timeout=30
        )

        if response.status_code == 200:
            result = response.json()
            if "error" in result:
                logger.error(f"MCP error: {result['error']['message']}")
                return False
            logger.info(f"Email sent to {to_email}")
            return True

        logger.error(f"MCP HTTP error: {response.status_code}")
        return False

    except Exception as e:
        logger.error(f"MCP exception: {e}")
        return False


def send_outreach_emails(drafts_path: str = None) -> dict:
    path = drafts_path or settings.OUTREACH_FILE
    data = read_json(path)

    if not data:
        logger.error(f"Drafts file not found: {path}")
        return {"sent": 0, "skipped": 0, "errors": 0}

    drafts = data.get("drafts", [])
    sent = skipped = errors = 0

    for draft in drafts:
        buyer_email = draft.get("buyer_email")
        company = draft.get("company_name", "")

        if not buyer_email:
            logger.warning(f"Skipping {company} — no email")
            skipped += 1
            continue

        success = send_single_email(
            to_email=buyer_email,
            to_name=draft.get("buyer_name", ""),
            subject=draft.get("subject", ""),
            body=draft.get("body", ""),
        )

        if success:
            sent += 1
        else:
            errors += 1

    logger.info(f"Email summary: {sent} sent, {skipped} skipped, {errors} errors")
    return {"sent": sent, "skipped": skipped, "errors": errors}