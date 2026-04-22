from pydantic import BaseModel
from typing import List, Optional
from config.constants import LeadTier
from models.company import Company


class ScoredLead(Company):
    tier: Optional[str] = None

    def assign_tier(self, tier1_threshold: int, tier2_threshold: int):
        if self.score is None:
            return
        if self.score >= tier1_threshold:
            self.tier = LeadTier.TIER1
        elif self.score >= tier2_threshold:
            self.tier = LeadTier.TIER2
        else:
            self.tier = LeadTier.TIER3


class LeadsFile(BaseModel):
    run_info: dict
    companies: List[Company] = []