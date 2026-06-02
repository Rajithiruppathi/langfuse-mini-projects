"""
agents/research_agent.py
------------------------
Research Agent — synthesizes a detailed company research report using Gemini 2.5 Flash.

It receives pre-fetched data from two tools:
  - web_results   : from web_search_tool (news, descriptions, key facts)
  - company_data  : from company_lookup  (structured DB record)

It combines both into a single structured prompt and asks Gemini to write
a professional research report covering: overview, services, market position, and findings.
"""
import os
import time
from google import genai
from google.genai import types

# Importing lf also triggers load_dotenv(), so GEMINI_API_KEY is available after this line
from utils.langfuse_client import lf

# Gemini client — reads GEMINI_API_KEY from env (loaded by langfuse_client)
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

SYSTEM_PROMPT = """You are a professional market research analyst.
Given structured company data and web search findings, write a clear research report.

Format your output exactly like this:

COMPANY OVERVIEW
================
(2-3 sentences describing the company)

INDUSTRY & MARKET POSITION
===========================
(industry, country, size, competitive position)

KEY SERVICES / PRODUCTS
========================
(bullet list of main offerings)

RECENT DEVELOPMENTS
===================
(news and recent activity from the web search)

RESEARCH FINDINGS
=================
(your synthesis and key insights about this company)
"""


def research_agent(
    question: str,
    web_results: dict,
    company_data: dict,
) -> tuple[str, int]:
    """
    Build a structured research report using Gemini + tool data.

    Args:
        question     : The user's original research question
        web_results  : Output from web_search_tool
        company_data : Output from company_lookup
    Returns:
        (research_report, latency_ms)
    """
    # Build a structured prompt combining both data sources
    web_section = "\n".join(
        f"  {k}: {v}" for k, v in web_results.items() if k != "source"
    )
    db_section = "\n".join(
        f"  {k}: {v}" for k, v in company_data.items() if k != "error"
    )

    full_prompt = f"""User Question: {question}

--- Web Search Results ---
{web_section}

--- Company Database Record ---
{db_section}

Please write a structured research report based on all the above information."""

    t0 = time.time()

    with lf.start_as_current_observation(
        name="research-agent",
        as_type="generation",                    # shown as Generation in Langfuse
        input=full_prompt,
        model="gemini-2.5-flash",
        metadata={"agent": "research"},
    ) as obs:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=full_prompt,
            config=types.GenerateContentConfig(system_instruction=SYSTEM_PROMPT),
        )
        report = response.text
        latency_ms = round((time.time() - t0) * 1000)
        obs.update(output=report, metadata={"agent": "research", "latency_ms": latency_ms})

    return report, latency_ms
