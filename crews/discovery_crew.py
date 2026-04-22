from crewai import Crew
from tasks.discovery_tasks import get_scan_task, get_research_task
from agents.discovery_agents import get_market_scanner, get_account_researcher
from utils.logger import get_logger

logger = get_logger(__name__)

def run_discovery_crew(industry: str, location: str):
    logger.info(f"Starting discovery crew | industry={industry} | location={location}")

    scan_task = get_scan_task(industry, location)
    research_task = get_research_task(scan_task)

    crew = Crew(
        agents=[get_market_scanner(), get_account_researcher()],
        tasks=[scan_task, research_task],
        verbose=True
    )

    result = crew.kickoff()
    logger.info("Discovery crew finished")
    return result