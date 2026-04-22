from crewai import Crew
from tasks.qualification_tasks import get_scoring_task, get_mapping_task
from agents.qualification_agents import get_lead_scorer, get_offer_mapper
from utils.logger import get_logger

logger = get_logger(__name__)

def run_qualification_crew(target_companies: list):
    if not target_companies:
        logger.warning("No target companies passed to qualification crew")
        return None

    logger.info(f"Starting qualification crew for {len(target_companies)} companies")

    scoring_task = get_scoring_task(target_companies)
    mapping_task = get_mapping_task(scoring_task)

    crew = Crew(
        agents=[get_lead_scorer(), get_offer_mapper()],
        tasks=[scoring_task, mapping_task],
        verbose=True
    )

    result = crew.kickoff()
    logger.info("Qualification crew finished")
    return result