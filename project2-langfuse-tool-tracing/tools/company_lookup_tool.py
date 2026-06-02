"""
Simulated company lookup tool.
In a real project this would call an external API (e.g. Clearbit, Apollo).
Here we use a fake in-memory database to demonstrate tool tracing in Langfuse.
"""
import time
from utils.langfuse_client import lf

# Fake company database — simulates what a real API would return
COMPANY_DB = {
    "apple": {
        "name": "Apple Inc.",
        "industry": "Consumer Electronics & Software",
        "founded": 1976,
        "headquarters": "Cupertino, California",
        "revenue": "$383 billion (2023)",
        "products": ["iPhone", "Mac", "iPad", "Apple Watch", "iOS", "macOS"],
        "ceo": "Tim Cook",
    },
    "google": {
        "name": "Google LLC (Alphabet Inc.)",
        "industry": "Internet & Technology",
        "founded": 1998,
        "headquarters": "Mountain View, California",
        "revenue": "$307 billion (2023)",
        "products": ["Search", "YouTube", "Android", "Google Cloud", "Gemini"],
        "ceo": "Sundar Pichai",
    },
    "microsoft": {
        "name": "Microsoft Corporation",
        "industry": "Software & Cloud Computing",
        "founded": 1975,
        "headquarters": "Redmond, Washington",
        "revenue": "$212 billion (2023)",
        "products": ["Windows", "Azure", "Office 365", "Teams", "Copilot"],
        "ceo": "Satya Nadella",
    },
    "ekigai": {
        "name": "eKigai",
        "industry": "AI & Technology Consulting",
        "founded": 2020,
        "headquarters": "India",
        "revenue": "Private",
        "products": ["AI Solutions", "Data Analytics", "LLM Applications"],
        "ceo": "N/A",
    },
}


def company_lookup_tool(company_name: str) -> dict:
    """
    Look up company information from the simulated database.
    Traced in Langfuse as a 'tool' observation so you can see it
    separately from the AI agents in the dashboard.

    Args:
        company_name: Name of the company (e.g. "apple", "google")
    Returns:
        dict with company info, or an error dict if not found
    """
    t0 = time.time()

    with lf.start_as_current_observation(
        name="company-lookup-tool",
        as_type="tool",                          # shows as a Tool in Langfuse
        input={"company_name": company_name},
        metadata={"source": "simulated_db"},
    ) as obs:
        key = company_name.strip().lower()
        result = COMPANY_DB.get(
            key,
            {"error": f"Company '{company_name}' not found. Try: apple, google, microsoft, ekigai"}
        )

        latency_ms = round((time.time() - t0) * 1000)
        obs.update(output=result, metadata={"source": "simulated_db", "latency_ms": latency_ms})

    return result
