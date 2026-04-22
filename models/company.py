from pydantic import BaseModel, HttpUrl, Field
from typing import Optional
from config.constants import LeadStatus


class Company(BaseModel):
    company_name: str
    website: Optional[str] = None
    what_they_do: Optional[str] = None
    industry: Optional[str] = None
    estimated_size: Optional[str] = None
    location: Optional[str] = None
    is_target: bool = False
    status: str = LeadStatus.DISCOVERED

    # Enrichment fields
    buyer_name: Optional[str] = None
    buyer_title: Optional[str] = None
    buyer_linkedin: Optional[str] = None
    email: Optional[str] = None

    # Qualification fields
    score: Optional[int] = Field(default=None, ge=0, le=100)
    score_reason: Optional[str] = None
    pain_point: Optional[str] = None
    a2r_service: Optional[str] = None
    value_proposition: Optional[str] = None