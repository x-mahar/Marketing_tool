from crewai import Agent, LLM
from config.settings import settings
from prompts.discovery import (
    MARKET_SCANNER_ROLE, MARKET_SCANNER_GOAL, MARKET_SCANNER_BACKSTORY,
    ACCOUNT_RESEARCHER_ROLE, ACCOUNT_RESEARCHER_GOAL, ACCOUNT_RESEARCHER_BACKSTORY,
)

groq_llm = LLM(
    model="groq/llama-3.3-70b-versatile",
    api_key=settings.GROQ_API_KEY
)

def get_market_scanner() -> Agent:
    return Agent(
        role=MARKET_SCANNER_ROLE,
        goal=MARKET_SCANNER_GOAL,
        backstory=MARKET_SCANNER_BACKSTORY,
        verbose=True,
        allow_delegation=False,
        llm=groq_llm
    )

def get_account_researcher() -> Agent:
    return Agent(
        role=ACCOUNT_RESEARCHER_ROLE,
        goal=ACCOUNT_RESEARCHER_GOAL,
        backstory=ACCOUNT_RESEARCHER_BACKSTORY,
        verbose=True,
        allow_delegation=False,
        llm=groq_llm
    )