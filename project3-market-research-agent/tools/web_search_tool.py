"""
tools/web_search_tool.py
------------------------
Mock web search tool.

In a real project this would call an external search API (e.g. Serper, Tavily, Google).
For now, it returns pre-written realistic results for a set of known companies.

A time.sleep(1) is added to simulate real network latency so that
the delay appears clearly in Langfuse traces.
"""
import time
from utils.langfuse_client import lf

# ── Mock search database ──────────────────────────────────────────────────────
# Each entry simulates what a web search API would return.
MOCK_SEARCH_RESULTS: dict[str, dict] = {
    "tesla": {
        "title": "Tesla, Inc. — Electric Vehicles & Clean Energy",
        "description": (
            "Tesla designs and manufactures electric vehicles, battery energy storage, "
            "solar panels, and AI-powered self-driving technology. It is the world's "
            "most valuable automaker by market capitalisation."
        ),
        "recent_news": [
            "Tesla reports record deliveries in Q4 2024",
            "Cybertruck production ramps up at Gigafactory Texas",
            "Tesla FSD (Full Self-Driving) expanding to new markets",
        ],
        "key_facts": {
            "ceo": "Elon Musk",
            "employees": "~140,000",
            "market_cap": "$800B+ (2024)",
            "stock_ticker": "TSLA (NASDAQ)",
            "known_for": "Model S, Model 3, Model X, Model Y, Cybertruck, Powerwall, Solar Roof",
        },
        "source": "mock-web-search",
    },
    "apple": {
        "title": "Apple Inc. — Technology, Consumer Electronics & Software",
        "description": (
            "Apple is the world's most valuable company, known for iPhone, Mac, iPad, "
            "and a growing services ecosystem including the App Store, Apple Music, "
            "iCloud, and Apple Intelligence."
        ),
        "recent_news": [
            "Apple Intelligence rolls out across iPhone 16 lineup",
            "Apple Vision Pro sales exceed expectations in Asia",
            "Apple reports $120B quarterly revenue",
        ],
        "key_facts": {
            "ceo": "Tim Cook",
            "employees": "~160,000",
            "market_cap": "$3T+ (2024)",
            "stock_ticker": "AAPL (NASDAQ)",
            "known_for": "iPhone, MacBook, iPad, Apple Watch, AirPods, iOS, macOS",
        },
        "source": "mock-web-search",
    },
    "microsoft": {
        "title": "Microsoft Corporation — Cloud, Software & AI",
        "description": (
            "Microsoft is a global technology leader in cloud computing (Azure), "
            "productivity software (Office 365), gaming (Xbox), and enterprise AI "
            "solutions powered by its partnership with OpenAI."
        ),
        "recent_news": [
            "Microsoft Copilot embedded across all Office 365 products",
            "Azure AI revenue grows 50% year-over-year",
            "Microsoft acquires AI startup for $1.5B",
        ],
        "key_facts": {
            "ceo": "Satya Nadella",
            "employees": "~220,000",
            "market_cap": "$3T+ (2024)",
            "stock_ticker": "MSFT (NASDAQ)",
            "known_for": "Windows, Azure, Office 365, Teams, GitHub, Xbox, Copilot",
        },
        "source": "mock-web-search",
    },
    "openai": {
        "title": "OpenAI — Artificial Intelligence Research & Products",
        "description": (
            "OpenAI is an AI research company behind ChatGPT, GPT-4, DALL-E, Sora, "
            "and the Whisper speech model. It has become the fastest-growing tech "
            "company in history, reaching 200M weekly users in 2024."
        ),
        "recent_news": [
            "OpenAI releases GPT-4o with real-time voice and vision",
            "OpenAI launches o1 reasoning model for complex tasks",
            "OpenAI valuation reaches $157B after latest funding round",
        ],
        "key_facts": {
            "ceo": "Sam Altman",
            "employees": "~3,000",
            "valuation": "$157B (2024)",
            "stock_ticker": "Private",
            "known_for": "ChatGPT, GPT-4, DALL-E, Sora, Whisper, Codex",
        },
        "source": "mock-web-search",
    },
    "ekigai": {
        "title": "eKigai — AI-Powered Business Development & Consulting",
        "description": (
            "eKigai helps businesses grow by combining artificial intelligence with "
            "strategic consulting. It builds custom AI solutions, market research tools, "
            "and LLM-powered applications tailored to enterprise needs in the UAE market."
        ),
        "recent_news": [
            "eKigai launches AI agent suite for SME market research",
            "eKigai partners with regional enterprises for AI transformation",
            "eKigai publishes open-source LLM tracing toolkit on GitHub",
        ],
        "key_facts": {
            "founded": "2024",
            "headquarters": "UAE",
            "focus": "AI Business Development, LLM Applications, Market Research",
            "known_for": "AI consulting, custom LLM agents, Langfuse-based observability",
        },
        "source": "mock-web-search",
    },
}

# Fallback for companies not in the database
_NOT_FOUND = {
    "error": "No web results found. Try: tesla, apple, microsoft, openai, ekigai",
    "source": "mock-web-search",
}


def web_search_tool(company_name: str) -> tuple[dict, int]:
    """
    Simulate a web search for the given company.

    Steps:
    1. Wait 1 second to simulate real network latency
    2. Look up mock results from MOCK_SEARCH_RESULTS
    3. Trace the call in Langfuse as a 'tool' observation

    Args:
        company_name: Company to search for (e.g. "tesla", "ekigai")
    Returns:
        (search_results dict, latency_ms)
    """
    t0 = time.time()

    with lf.start_as_current_observation(
        name="web-search-tool",
        as_type="tool",                          # displayed as Tool in Langfuse
        input={"query": company_name},
        metadata={"source": "mock_search_db"},
    ) as obs:
        # Simulate real-world API latency (remove in production)
        time.sleep(1)

        key = company_name.strip().lower()
        result = MOCK_SEARCH_RESULTS.get(key, _NOT_FOUND)

        latency_ms = round((time.time() - t0) * 1000)
        obs.update(
            output=result,
            metadata={"source": "mock_search_db", "latency_ms": latency_ms, "found": "error" not in result},
        )

    return result, latency_ms
