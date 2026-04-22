from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):

    # ── LLM ──
    GROQ_API_KEY: str

    # ── Lead Finding ──
    HUNTER_API_KEY: str

    # ── MCP Server ──
    MCP_SERVER_URL: str
    MCP_API_TOKEN: str

    # ── Email Sending ──
    MAILJET_API_KEY: str
    MAILJET_SECRET_KEY: str
    FROM_EMAIL: str
    FROM_NAME: str

    # ── Pipeline Defaults ──
    DEFAULT_INDUSTRY: str = "finance technology"
    DEFAULT_LOCATION: str = "United States"

    # ── Scoring Thresholds ──
    TIER1_SCORE_THRESHOLD: int = 75
    TIER2_SCORE_THRESHOLD: int = 50

    # ── Output Paths ──
    OUTPUT_DIR: str = "output"
    LEADS_FILE: str = "output/leads.json"
    NURTURE_FILE: str = "output/nurture_queue.json"
    WATCHLIST_FILE: str = "output/watchlist.json"
    OUTREACH_FILE: str = "output/outreach_drafts.json"

    # ── Logs ──
    LOG_DIR: str = "logs"
    LOG_FILE: str = "logs/app.log"
    LOG_LEVEL: str = "INFO"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()