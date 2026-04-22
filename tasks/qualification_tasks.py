from crewai import Task
from agents.qualification_agents import get_lead_scorer, get_offer_mapper
from prompts.qualification import (
    scoring_task_description, SCORING_TASK_EXPECTED_OUTPUT,
    mapping_task_description, MAPPING_TASK_EXPECTED_OUTPUT,
)

def get_scoring_task(target_companies: list) -> Task:
    return Task(
        description=scoring_task_description(target_companies),
        expected_output=SCORING_TASK_EXPECTED_OUTPUT,
        agent=get_lead_scorer()
    )

def get_mapping_task(scoring_task: Task) -> Task:
    return Task(
        description=mapping_task_description(),
        expected_output=MAPPING_TASK_EXPECTED_OUTPUT,
        agent=get_offer_mapper(),
        context=[scoring_task]
    )