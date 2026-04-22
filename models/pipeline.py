from pydantic import BaseModel
from typing import List
from models.company import Company


class PipelineState(BaseModel):
    # Input
    industry: str = "finance technology"
    location: str = "United States"

    # Discovery
    total_discovered: int = 0
    total_targets: int = 0

    # Enrichment
    total_emails_found: int = 0

    # Qualification
    total_scored: int = 0
    tier1_leads: List[Company] = []
    tier2_leads: List[Company] = []
    tier3_leads: List[Company] = []

    # Outreach
    emails_sent: int = 0
    emails_skipped: int = 0