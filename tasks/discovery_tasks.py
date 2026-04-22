from crewai import Task
from agents.discovery_agents import get_market_scanner, get_account_researcher
from prompts.discovery import (
    scan_task_description, SCAN_TASK_EXPECTED_OUTPUT,
    research_task_description, RESEARCH_TASK_EXPECTED_OUTPUT,
)

def get_scan_task(industry: str, location: str) -> Task:
    return Task(
        description=scan_task_description(industry, location),
        expected_output=SCAN_TASK_EXPECTED_OUTPUT,
        agent=get_market_scanner()
    )

def get_research_task(scan_task: Task) -> Task:
    return Task(
        description=research_task_description(),
        expected_output=RESEARCH_TASK_EXPECTED_OUTPUT,
        agent=get_account_researcher(),
        context=[scan_task]
    )