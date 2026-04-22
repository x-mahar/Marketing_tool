from crewai.flow.flow import Flow, listen, start, router, or_
from pydantic import BaseModel
from typing import List

from config.settings import settings
from utils.logger import get_logger
from orchestrator import Orchestrator
from tools.approval.approval_window import ApprovalWindow

logger = get_logger(__name__)


# ── State ──
class LeadGenState(BaseModel):
    industry: str = settings.DEFAULT_INDUSTRY
    location: str = settings.DEFAULT_LOCATION
    total_discovered: int = 0
    total_targets: int = 0
    total_emails_found: int = 0
    total_scored: int = 0
    tier1_leads: List[dict] = []
    tier2_leads: List[dict] = []
    tier3_leads: List[dict] = []
    emails_sent: int = 0
    emails_skipped: int = 0


class LeadGenFlow(Flow[LeadGenState]):

    def __init__(self):
        super().__init__()
        self.orchestrator = Orchestrator()

    # ── Step 1: Discovery ──
    @start()
    def discover_companies(self):
        print("\n=== A2R Lead Generation Pipeline ===")
        print("--- Step 1: Discovering Companies ---")

        companies = self.orchestrator.run_discovery(
            industry=self.state.industry,
            location=self.state.location,
        )

        self.state.total_discovered = len(companies)
        self.state.total_targets = sum(1 for c in companies if c.get("is_target"))
        print(f"✅ {self.state.total_discovered} companies discovered | "
              f"{self.state.total_targets} targets\n")

    # ── Step 2: Enrichment ──
    @listen(discover_companies)
    def enrich_leads(self):
        print("--- Step 2: Finding Decision Makers & Emails ---")

        count = self.orchestrator.run_enrichment()
        self.state.total_emails_found = count
        print(f"✅ {count} emails found\n")

    # ── Step 3: Qualification ──
    @listen(enrich_leads)
    def score_leads(self):
        print("--- Step 3: Scoring & Qualifying Leads ---")

        tier1, tier2, tier3 = self.orchestrator.run_qualification()

        self.state.tier1_leads = tier1
        self.state.tier2_leads = tier2
        self.state.tier3_leads = tier3
        self.state.total_scored = len(tier1) + len(tier2) + len(tier3)

        print(f"✅ Scoring done:")
        print(f"   Tier 1 (send now)  : {len(tier1)}")
        print(f"   Tier 2 (nurture)   : {len(tier2)}")
        print(f"   Tier 3 (watchlist) : {len(tier3)}\n")

    # ── Router ──
    @router(score_leads)
    def route_leads(self):
        if self.state.tier1_leads:
            return "send_emails"
        return "no_emails"

    # ── Step 4a: Outreach ──
    @listen("send_emails")
    def write_and_send_emails(self):
        print("--- Step 4: Writing Personalized Emails ---")

        self.orchestrator.run_outreach(self.state.tier1_leads)
        print("✅ Email drafts ready\n")

        print("--- Step 5: Opening Approval Window ---")
        app = ApprovalWindow()
        app.run()

    # ── Step 4b: No Tier 1 leads ──
    @listen("no_emails")
    def save_nurture_queue(self):
        print("--- Step 4: No Tier 1 leads — saving queues ---")
        self.orchestrator.save_queues(
            self.state.tier2_leads,
            self.state.tier3_leads,
        )
        print("✅ Nurture queue and watchlist saved\n")

    # ── Final Summary ──
    @listen(or_(write_and_send_emails, save_nurture_queue))
    def final_summary(self):
        self.orchestrator.save_queues(
            self.state.tier2_leads,
            self.state.tier3_leads,
        )

        print(f"""
=== Pipeline Complete ===
Discovered  : {self.state.total_discovered}
Targets     : {self.state.total_targets}
Emails found: {self.state.total_emails_found}
Scored      : {self.state.total_scored}
Tier 1      : {len(self.state.tier1_leads)}
Tier 2      : {len(self.state.tier2_leads)}
Tier 3      : {len(self.state.tier3_leads)}
Sent        : {self.state.emails_sent}
Skipped     : {self.state.emails_skipped}
========================
        """)
        logger.info("Pipeline complete")