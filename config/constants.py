# ── Lead Status ──
class LeadStatus:
    DISCOVERED = "discovered"
    ENRICHED = "enriched"
    QUALIFIED = "qualified"
    OUTREACH_SENT = "outreach_sent"
    NURTURE = "nurture"
    WATCHLIST = "watchlist"
    REJECTED = "rejected"


# ── Lead Tiers ──
class LeadTier:
    TIER1 = "tier1"   # Score >= 75 → send now
    TIER2 = "tier2"   # Score >= 50 → nurture
    TIER3 = "tier3"   # Score <  50 → watchlist


# ── Pipeline Steps ──
class PipelineStep:
    DISCOVERY     = "discovery"
    ENRICHMENT    = "enrichment"
    QUALIFICATION = "qualification"
    OUTREACH      = "outreach"
    APPROVAL      = "approval"
    COMPLETE      = "complete"