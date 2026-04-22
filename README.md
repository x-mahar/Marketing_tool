# A2R Lead Generation System

**An AI-powered multi-agent system that automatically discovers potential clients, enriches their contact data, scores them, and sends personalized outreach emails — built for A2R Software Solutions.**

---

## Table of Contents

- [What This System Does](#what-this-system-does)
- [What is CrewAI](#what-is-crewai)
- [What is MCP](#what-is-mcp)
- [Project Structure](#project-structure)
- [How It Works](#how-it-works)
- [Agent Architecture](#agent-architecture)
- [How CrewAI Connects to MCP](#how-crewai-connects-to-mcp)
- [Setup & Installation](#setup--installation)
- [Running the System](#running-the-system)
- [Output Files](#output-files)
- [Environment Variables](#environment-variables)

---

## What This System Does

This system runs a full B2B lead generation pipeline automatically:

```
YC Company Database
        ↓
Discover 15 real companies (Finance, Retail, Tech)
        ↓
Find CTO/VP decision maker at each company (via LinkedIn + DuckDuckGo)
        ↓
Find their email address (via Hunter.io API)
        ↓
Score each lead 0-100 based on fit for A2R
        ↓
Score >= 75  → Write personalized email → Send via Mailjet
Score 50-74  → Save to nurture queue
Score < 50   → Save to watchlist
        ↓
Full summary saved to output/leads.json
```

**Weekly target:** 20 qualified leads, 2-3 replies leading to sales conversations.

---

## What is CrewAI

CrewAI is an open-source framework for building **multi-agent AI systems**. Instead of using one AI to do everything, CrewAI lets you create a team of specialized AI agents that each have a specific role, goal, and backstory — just like a real team.

### Core CrewAI Concepts Used in This Project

**Agent**
An AI worker with a specific role and expertise. Each agent has:
- `role` — what they are (e.g. "Market Scanner")
- `goal` — what they're trying to achieve
- `backstory` — their background and expertise (this shapes how the LLM responds)
- `llm` — which AI model powers them (we use Groq's Llama 3.3)

```python
market_scanner = Agent(
    role="Market Scanner",
    goal="Find 10 potential client companies in the target industry",
    backstory="You are an expert B2B market researcher...",
    llm=groq_llm
)
```

**Task**
A specific job assigned to an agent. Each task has:
- `description` — detailed instructions for what to do
- `expected_output` — what format the result should be in
- `agent` — which agent does this task
- `context` — results from previous tasks to use as input

```python
scan_task = Task(
    description="Review this list of companies and filter...",
    expected_output="A Python list of dicts with company_name and website",
    agent=market_scanner
)
```

**Crew**
A team of agents working together on a set of tasks in sequence.

```python
crew = Crew(
    agents=[market_scanner, account_researcher],
    tasks=[scan_task, research_task],
    verbose=True
)
result = crew.kickoff()
```

**Flow**
CrewAI Flow is a higher-level orchestration layer that adds conditional routing between crews. It lets you build pipelines where different paths execute based on data — for example, only sending emails to leads that scored above 75.

```python
class LeadGenFlow(Flow[LeadGenState]):
    @start()
    def discover_companies(self): ...

    @listen(discover_companies)
    def enrich_leads(self): ...

    @router(score_leads)
    def route_leads(self):
        if len(self.state.tier1_leads) > 0:
            return "send_emails"
        return "no_emails"
```

---

## What is MCP

MCP (Model Context Protocol) is an open standard for connecting AI applications to external tools and services. Think of it like a USB-C port — it provides a standardized way for AI agents to call external tools.

### This Project's MCP Architecture

This project includes a **custom MCP Server** (`email_mcp/`) that wraps the Mailjet email API and exposes it as an MCP tool that the lead generation system can call.

```
LeadGen System (CrewAI)
        ↓
tools/gmail_sender.py
        ↓  HTTP POST JSON-RPC 2.0
MCP Server (localhost:8000)
        ↓  Mailjet API
📧 Email delivered to CTO inbox
```

**The MCP Server exposes one tool:**

```json
{
  "name": "send_email",
  "description": "Send a single email using Mailjet",
  "inputSchema": {
    "to_email": "...",
    "subject": "...",
    "text_content": "...",
    "from_email": "...",
    "mailjet_api_key": "...",
    "mailjet_secret_key": "..."
  }
}
```

**How the call works (JSON-RPC 2.0):**

```json
POST http://localhost:8000/mcp?api_token=token123
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/call",
  "params": {
    "name": "send_email",
    "arguments": {
      "to_email": "cto@company.com",
      "subject": "...",
      "text_content": "...",
      "from_email": "a2rsoftware2025@gmail.com",
      "from_name": "A2R Software Solutions",
      "mailjet_api_key": "...",
      "mailjet_secret_key": "..."
    }
  }
}
```

---

## Project Structure

```
leadgen_a2r/
│
├── config/
│   ├── settings.py
│   ├── constants.py
│   └── __init__.py
│
├── models/
│   ├── company.py
│   ├── lead.py
│   ├── outreach.py
│   ├── pipeline.py
│   └── __init__.py
│
├── prompts/
│   ├── discovery.py
│   ├── qualification.py
│   ├── outreach.py
│   └── __init__.py
│
├── agents/
│   ├── discovery_agents.py
│   ├── qualification_agents.py
│   ├── outreach_agents.py
│   └── __init__.py
│
├── tasks/
│   ├── discovery_tasks.py
│   ├── qualification_tasks.py
│   ├── outreach_tasks.py
│   └── __init__.py
│
├── crews/
│   ├── discovery_crew.py
│   ├── qualification_crew.py
│   ├── outreach_crew.py
│   └── __init__.py
│
├── tools/
│   ├── search/
│   │   ├── google_scraper.py
│   │   ├── buyer_finder.py
│   │   └── __init__.py
│   ├── enrichment/
│   │   ├── buyer_enrichment.py
│   │   ├── email_finder.py
│   │   └── __init__.py
│   ├── outreach/
│   │   ├── gmail_sender.py
│   │   └── __init__.py
│   ├── approval/
│   │   ├── approval_window.py
│   │   └── __init__.py
│   └── __init__.py
│
├── services/
│   ├── lead_service.py
│   ├── outreach_service.py
│   ├── qualification_service.py
│   └── __init__.py
│
├── utils/
│   ├── logger.py
│   ├── file_handler.py
│   ├── parser.py
│   ├── validators.py
│   ├── helpers.py
│   └── __init__.py
│
├── knowledge/
│   ├── a2r_services.txt
│   ├── case_studies.txt
│   └── email_examples.txt
│
├── output/
│   ├── leads.json
│   ├── nurture_queue.json
│   ├── outreach_drafts.json
│   └── watchlist.json
│
├── logs/
│   └── app.log
│
├── tests/
│   ├── test_crews/
│   ├── test_tools/
│   ├── test_services/
│   └── __init__.py
│
├── orchestrator.py
├── flow.py
├── main.py
├── .env
├── .env.example
├── .gitignore
└── requirements.txt
```

---

## How It Works

### Step 1 — Company Discovery (`discovery_crew.py`)

**Data Source:** Y Combinator public API (`https://api.ycombinator.com/v0.1/companies`)

Fetches real, active, US-based companies filtered by industry. Two agents work in sequence:

- **Market Scanner Agent** — filters the raw list to keep only companies that match A2R's target profile (Finance, Retail, Technology, 50-500 employees)
- **Account Researcher Agent** — for each company, builds a full profile: website, what they do, industry, size, location, and whether they are a target (`is_target: true/false`)

Output saved to `output/leads.json`.

### Step 2 — Buyer & Email Enrichment (`buyer_enrichment.py`)

For each `is_target: true` company:

1. **Buyer Finder** searches DuckDuckGo for `"CompanyName CTO site:linkedin.com/in"` and extracts the person's name, title, and LinkedIn URL
2. **Email Finder** calls Hunter.io API with the buyer's name and company domain to find their verified email address

Both results saved back to `output/leads.json`.

### Step 3 — Scoring & Qualification (`qualification_crew.py`)

Two agents score and map each lead:

- **Lead Scorer Agent** — scores each company 0-100 based on: Industry Fit (20pts), Company Size (10pts), Role Match (15pts), Service Match (20pts), Buying Signals (25pts), Urgency (10pts)
- **Offer Mapper Agent** — for leads scoring 50+, maps the most relevant A2R service to their specific pain point and writes a one-sentence value proposition

Scores saved back to `output/leads.json`.

### Step 4 — Outreach Writing (`outreach_crew.py`)

For Tier 1 leads (score >= 75):

- **Outreach Writer Agent** — writes a personalized cold email under 100 words using A2R's knowledge files (services, case studies, email examples)
- **Compliance Agent** — reviews every email for spam words, fake claims, weak CTAs, and fixes them before saving

Drafts saved to `output/outreach_drafts.json`.

### Step 5 — Email Sending (`gmail_sender.py` + MCP Server)

Reads `outreach_drafts.json` and for each draft with a real email address, calls the local MCP Server via HTTP POST. The MCP Server authenticates the request with an API token, then calls Mailjet to deliver the email.

### Flow Routing (`flow.py`)

```
discover_companies
      ↓
enrich_leads
      ↓
score_leads
      ↓
   router
  ↙     ↘
Tier1   No Tier1
exists  exists
  ↓       ↓
write   save
send    nurture
  ↓       ↓
final_summary
      ↓
Save nurture_queue.json + watchlist.json
```

---

## Agent Architecture

| Agent | Crew | Powered By | Job |
|-------|------|-----------|-----|
| Market Scanner | Discovery | Groq Llama 3.3 | Filters companies by target profile |
| Account Researcher | Discovery | Groq Llama 3.3 | Builds full company profiles |
| Lead Scorer | Qualification | Groq Llama 3.3 | Scores leads 0-100 |
| Offer Mapper | Qualification | Groq Llama 3.3 | Maps A2R services to pain points |
| Outreach Writer | Outreach | Groq Llama 3.3 | Writes personalized cold emails |
| Compliance Agent | Outreach | Groq Llama 3.3 | Reviews and fixes emails |

---

## How CrewAI Connects to MCP

CrewAI agents do not call MCP directly. The connection works like this:

```
CrewAI Agent (Outreach Writer)
        ↓ produces email draft
outreach_drafts.json
        ↓ read by
tools/gmail_sender.py (Python function)
        ↓ HTTP POST JSON-RPC 2.0
email_mcp/main.py (FastAPI MCP Server on port 8000)
        ↓ authenticated with API token
email_mcp/mcp_tools.py (tool handler)
        ↓ calls
email_mcp/email_sender.py (Mailjet API wrapper)
        ↓
📧 Email sent to CTO inbox
```

The MCP server runs as a **separate process** that must be started before the pipeline runs:

```bash
# Terminal 1 — Start MCP Server
cd email_mcp
python main.py

# Terminal 2 — Run Lead Gen Pipeline
cd leadgen_a2r
python main.py
```

---

## Setup & Installation

### Prerequisites

- Python 3.11 (not 3.12+ or 3.14)
- Git

### Installation

```bash
# Clone the project
git clone <repo-url>
cd leadgen_a2r

# Create virtual environment with Python 3.11
py -3.11 -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Mac/Linux

# Install dependencies
pip install crewai groq playwright beautifulsoup4 requests python-dotenv ddgs litellm dnspython

# Install Playwright browser
playwright install chromium
```

### API Keys Required

| Service | Free Tier | Purpose |
|---------|-----------|---------|
| Groq | Free | Powers all AI agents (Llama 3.3) |
| Hunter.io | 25/month | Finds verified email addresses |
| Mailjet | 200/day | Sends outreach emails |
| MCP Server | Self-hosted | Routes emails via Mailjet |

---

## Running the System

### Step 1 — Start MCP Email Server

```bash
cd D:\coding\A2R\MCP\email_mcp
python main.py
# Server starts on http://localhost:8000
```

### Step 2 — Run Lead Gen Pipeline

```bash
cd D:\coding\A2R\leadgen_a2r
venv\Scripts\activate
python main.py
```

### What Happens

```
=== A2R Lead Generation System ===
--- Step 1: Discovering Companies ---     (~30 seconds)
--- Step 2: Finding Decision Makers ---   (~60 seconds)
--- Step 3: Scoring & Qualifying ---      (~30 seconds)
--- Step 4: Writing & Sending Emails ---  (~30 seconds)

=== Pipeline Complete ===
Total discovered  : 15
Target companies  : 9
Emails found      : 3
Leads scored      : 9
Tier 1 (sent)     : 4
Tier 2 (nurture)  : 3
Tier 3 (watchlist): 2
Emails sent       : 2
```

---

## Output Files

| File | Description |
|------|-------------|
| `output/leads.json` | All 15 companies with full profiles, scores, buyer info, emails |
| `output/outreach_drafts.json` | Personalized email drafts for Tier 1 leads |
| `output/nurture_queue.json` | Leads scored 50-74, follow up in 2 weeks |
| `output/watchlist.json` | Leads scored < 50, monitor for buying signals |

---

## Environment Variables

### `leadgen_a2r/.env`

```env
# AI
GROQ_API_KEY=your_groq_api_key

# Lead Finding
HUNTER_API_KEY=your_hunter_api_key

# MCP Server Connection
MCP_SERVER_URL=http://localhost:8000
MCP_API_TOKEN=token123

# Email Sending
MAILJET_API_KEY=your_mailjet_public_key
MAILJET_SECRET_KEY=your_mailjet_secret_key
FROM_EMAIL=your@email.com
FROM_NAME=A2R Software Solutions
```

### `email_mcp/.env`

```env
HOST=0.0.0.0
PORT=8000
VALID_API_TOKENS=token123
MAILJET_API_KEY=your_mailjet_public_key
MAILJET_SECRET_KEY=your_mailjet_secret_key
```

---

## Tech Stack

| Layer | Tool | Cost |
|-------|------|------|
| AI Brain | Groq API (Llama 3.3 70B) | Free |
| Agent Framework | CrewAI | Free / Open Source |
| Company Data | YC Combinator API | Free |
| Buyer Finding | DuckDuckGo + LinkedIn public | Free |
| Email Finding | Hunter.io | 25 searches/month free |
| Email Sending | Mailjet via custom MCP Server | 200 emails/day free |
| Storage | JSON files | Free |
| Hosting | Local machine | Free |

---

*A2R Software Solutions | Confidential Internal Document | 2026*