from config.settings import settings
from utils.logger import get_logger
from crews.discovery_crew import run_discovery_crew
from crews.qualification_crew import run_qualification_crew
from crews.outreach_crew import run_outreach_crew
from tools.enrichment.buyer_enrichment import enrich_leads
from services.lead_service import (
    save_discovered_companies,
    save_qualification_results,
    get_enriched_emails_count,
    get_target_companies,
)
from services.outreach_service import save_outreach_drafts, save_tier_queues

logger = get_logger(__name__)


class Orchestrator:

    # ── Step 1: Discovery ──
    def run_discovery(self, industry: str, location: str) -> list[dict]:
        logger.info("Step 1: Discovering companies")
        result = run_discovery_crew(industry, location)
        companies = save_discovered_companies(result, industry, location)
        logger.info(f"Discovered {len(companies)} companies")
        return companies

    # ── Step 2: Enrichment ──
    def run_enrichment(self) -> int:
        logger.info("Step 2: Enriching leads with buyers & emails")
        enrich_leads()
        count = get_enriched_emails_count()
        logger.info(f"Emails found: {count}")
        return count

    # ── Step 3: Qualification ──
    def run_qualification(self) -> tuple[list, list, list]:
        logger.info("Step 3: Qualifying and scoring leads")
        targets = get_target_companies()
        result = run_qualification_crew(targets)
        tier1, tier2, tier3 = save_qualification_results(result)
        logger.info(f"Tiers — T1:{len(tier1)} T2:{len(tier2)} T3:{len(tier3)}")
        return tier1, tier2, tier3

    # ── Step 4: Outreach ──
    def run_outreach(self, tier1_leads: list) -> list[dict]:
        logger.info("Step 4: Writing outreach emails")
        result = run_outreach_crew(tier1_leads)
        drafts = save_outreach_drafts(result)
        logger.info(f"Email drafts saved: {len(drafts)}")
        return drafts

    # ── Step 5: Save Queues ──
    def save_queues(self, tier2: list, tier3: list) -> None:
        logger.info("Step 5: Saving nurture queue and watchlist")
        save_tier_queues(tier2, tier3)