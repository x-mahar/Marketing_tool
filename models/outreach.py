from pydantic import BaseModel, EmailStr
from typing import Optional


class EmailDraft(BaseModel):
    company_name: str
    buyer_name: str
    buyer_email: Optional[str] = None
    subject: str
    body: str
    approved: bool = False
    sent: bool = False


class OutreachFile(BaseModel):
    total: int = 0
    drafts: list[EmailDraft] = []