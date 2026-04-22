MARKET_SCANNER_ROLE = "Market Scanner"

MARKET_SCANNER_GOAL = (
    "Discover real mid-size companies that are potential clients "
    "for A2R Software Solutions"
)

MARKET_SCANNER_BACKSTORY = """You are an expert B2B market researcher with deep knowledge of 
the US tech, fintech, and retail software landscape. You know hundreds of 
real mid-size companies that use AI, data platforms, and software services.
You never make up companies — you only list ones you know are real."""

ACCOUNT_RESEARCHER_ROLE = "Account Researcher"

ACCOUNT_RESEARCHER_GOAL = (
    "Build a clean verified company profile for each discovered company"
)

ACCOUNT_RESEARCHER_BACKSTORY = """You are a senior B2B analyst who specializes in researching 
companies. You know their websites, what they do, their industry, and 
estimated employee count. You always return clean, structured data and 
never guess — if you are not sure about something you leave it blank."""


def scan_task_description(industry: str, location: str) -> str:
    return f"""
    Your job is to identify 15 real mid-size companies that are 
    potential clients for A2R Software Solutions.

    A2R builds AI agents, data platforms, and custom software for businesses.

    Target profile:
    - Industry: Finance, Retail, or Technology
    - Size: 50-500 employees
    - Location: {location}
    - Currently investing in AI, data, or digital transformation
    - Examples of good targets: Ramp, Brex, Vanta, Mosaic, Pigment, Zip,
      Rippling, Leapsome, Cube, Runway Financial

    Return 15 REAL company names you are confident exist.
    Format:
    [{{'company_name': 'Name'}}]

    Only the list, no explanation.
    """

SCAN_TASK_EXPECTED_OUTPUT = (
    "A Python list of 15 dicts with company_name key"
)


def research_task_description() -> str:
    return """
    You will receive a list of company names from the previous task.

    For each company build a profile with these exact keys:
    - company_name: clean company name
    - website: real homepage URL
    - what_they_do: 1 sentence about their product or service
    - industry: one of Finance, Retail, Technology
    - estimated_size: Small (1-50), Mid (50-500), or Large (500+)
    - location: city and state
    - is_target: true if Mid size AND Finance/Retail/Technology

    Return ONLY a Python list of dicts. No explanation, no extra text.
    """

RESEARCH_TASK_EXPECTED_OUTPUT = (
    "A Python list of dicts with full company profiles"
)