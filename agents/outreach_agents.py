from crewai import Agent, LLM
from config.settings import settings
from utils.file_handler import read_text
from prompts.outreach import (
    OUTREACH_WRITER_ROLE, OUTREACH_WRITER_GOAL, outreach_writer_backstory,
    COMPLIANCE_AGENT_ROLE, COMPLIANCE_AGENT_GOAL, COMPLIANCE_AGENT_BACKSTORY,
)

groq_llm = LLM(
    model="groq/llama-3.3-70b-versatile",
    api_key=settings.GROQ_API_KEY
)

def get_outreach_writer() -> Agent:
    a2r_services = read_text("knowledge/a2r_services.txt")
    email_examples = read_text("knowledge/email_examples.txt")
    return Agent(
        role=OUTREACH_WRITER_ROLE,
        goal=OUTREACH_WRITER_GOAL,
        backstory=outreach_writer_backstory(a2r_services, email_examples),
        verbose=True,
        allow_delegation=False,
        llm=groq_llm
    )

def get_compliance_agent() -> Agent:
    return Agent(
        role=COMPLIANCE_AGENT_ROLE,
        goal=COMPLIANCE_AGENT_GOAL,
        backstory=COMPLIANCE_AGENT_BACKSTORY,
        verbose=True,
        allow_delegation=False,
        llm=groq_llm
    )