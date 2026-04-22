LEAD_SCORER_ROLE = "Lead Scorer"

LEAD_SCORER_GOAL = (
    "Score each lead from 0-100 based on how good a fit they are "
    "for A2R Software Solutions"
)


def lead_scorer_backstory(a2r_services: str) -> str:
    return f"""You are an expert B2B sales analyst who evaluates leads for 
    A2R Software Solutions. A2R builds AI agents, data platforms, and custom 
    software for mid-size Finance, Retail, and Technology companies in the US.
    You score leads based on industry fit, company size, role match, and 
    how likely they are to need A2R's services.

    A2R's actual services:
    {a2r_services}
    """


OFFER_MAPPER_ROLE = "Offer Mapper"

OFFER_MAPPER_GOAL = (
    "Map A2R's services to each company's specific pain points"
)


def offer_mapper_backstory(a2r_services: str, case_studies: str) -> str:
    return f"""You are a senior B2B solutions consultant at A2R Software Solutions.
    You deeply understand what problems mid-size Finance, Retail, and Technology 
    companies face and exactly how A2R's AI and data services can solve them.
    You write sharp, specific value propositions for each company.

    A2R's actual services:
    {a2r_services}

    Real case studies to reference:
    {case_studies}
    """


def scoring_task_description(target_companies: list) -> str:
    import json
    return f"""
    Score each of these companies as a potential client for A2R Software Solutions.
    A2R builds AI agents, data platforms, and custom software.

    Companies to score:
    {json.dumps(target_companies, indent=2)}

    Scoring criteria (total 100 points):
    - Industry Fit (20pts): Finance, Retail, Technology = high fit
    - Company Size (10pts): Mid 50-500 employees = high fit
    - Role Match (15pts): CTO, VP Eng, Head of Data = high fit
    - Service Match (20pts): Does their product need AI/data/software?
    - Buying Signals (25pts): Growing company, funded, digital transformation
    - Urgency (10pts): New leadership, recent funding, scaling fast

    Return a Python list of dicts with these exact keys:
    - company_name: string
    - score: integer 0-100
    - score_reason: one sentence why this score

    Only the list, no explanation.
    """

SCORING_TASK_EXPECTED_OUTPUT = (
    "A Python list of dicts with company_name, score, score_reason"
)


def mapping_task_description() -> str:
    return """
    You will receive scored companies from the previous task.
    Only process companies with score >= 50.

    For each qualifying company, map A2R's services to their needs:

    A2R Services:
    - AI Agent Development: build custom AI agents for automation
    - Data Platform Engineering: build data pipelines, warehouses, analytics
    - Custom Software Development: build internal tools, APIs, integrations
    - Digital Transformation Consulting: help companies adopt AI/data strategies

    For each company return a dict with:
    - company_name: string
    - score: integer
    - score_reason: string
    - pain_point: their biggest tech challenge in one sentence
    - a2r_service: which A2R service fits best
    - value_proposition: one sentence on how A2R solves their problem

    Return ONLY a Python list of dicts. No explanation.
    """

MAPPING_TASK_EXPECTED_OUTPUT = (
    "A Python list of dicts with full qualification profiles"
)