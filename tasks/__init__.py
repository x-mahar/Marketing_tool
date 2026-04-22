from .discovery_tasks import get_scan_task, get_research_task
from .qualification_tasks import get_scoring_task, get_mapping_task
from .outreach_tasks import get_writing_task, get_compliance_task

__all__ = [
    "get_scan_task", "get_research_task",
    "get_scoring_task", "get_mapping_task",
    "get_writing_task", "get_compliance_task",
]