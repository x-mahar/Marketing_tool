from crewai import Task
from agents.outreach_agents import get_outreach_writer, get_compliance_agent
from prompts.outreach import (
    writing_task_description, WRITING_TASK_EXPECTED_OUTPUT,
    compliance_task_description, COMPLIANCE_TASK_EXPECTED_OUTPUT,
)

def get_writing_task(qualified_leads: list) -> Task:
    return Task(
        description=writing_task_description(qualified_leads),
        expected_output=WRITING_TASK_EXPECTED_OUTPUT,
        agent=get_outreach_writer()
    )

def get_compliance_task(writing_task: Task) -> Task:
    return Task(
        description=compliance_task_description(),
        expected_output=COMPLIANCE_TASK_EXPECTED_OUTPUT,
        agent=get_compliance_agent(),
        context=[writing_task]
    )