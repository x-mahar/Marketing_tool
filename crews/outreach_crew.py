from crewai import Crew
from tasks.outreach_tasks import get_writing_task, get_compliance_task
from agents.outreach_agents import get_outreach_writer, get_compliance_agent
from utils.logger import get_logger

logger = get_logger(__name__)

def run_outreach_crew(qualified_leads: list):
    if not qualified_leads:
        logger.warning("No qualified leads passed to outreach crew")
        return None

    logger.info(f"Starting outreach crew for {len(qualified_leads)} leads")

    writing_task = get_writing_task(qualified_leads)
    compliance_task = get_compliance_task(writing_task)

    crew = Crew(
        agents=[get_outreach_writer(), get_compliance_agent()],
        tasks=[writing_task, compliance_task],
        verbose=True
    )

    result = crew.kickoff()
    logger.info("Outreach crew finished")
    return result