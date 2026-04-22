from crewai import Agent, LLM
from config.settings import settings
from utils.file_handler import read_text
from prompts.qualification import (
    LEAD_SCORER_ROLE, LEAD_SCORER_GOAL, lead_scorer_backstory,
    OFFER_MAPPER_ROLE, OFFER_MAPPER_GOAL, offer_mapper_backstory,
)

groq_llm = LLM(
    model="groq/llama-3.3-70b-versatile",
    api_key=settings.GROQ_API_KEY
)

def get_lead_scorer() -> Agent:
    a2r_services = read_text("knowledge/a2r_services.txt")
    return Agent(
        role=LEAD_SCORER_ROLE,
        goal=LEAD_SCORER_GOAL,
        backstory=lead_scorer_backstory(a2r_services),
        verbose=True,
        allow_delegation=False,
        llm=groq_llm
    )

def get_offer_mapper() -> Agent:
    a2r_services = read_text("knowledge/a2r_services.txt")
    case_studies = read_text("knowledge/case_studies.txt")
    return Agent(
        role=OFFER_MAPPER_ROLE,
        goal=OFFER_MAPPER_GOAL,
        backstory=offer_mapper_backstory(a2r_services, case_studies),
        verbose=True,
        allow_delegation=False,
        llm=groq_llm
    )