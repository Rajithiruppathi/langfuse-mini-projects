"""
tools/company_lookup.py
-----------------------
Local company database lookup tool.

This simulates a structured internal database (like a CRM or data warehouse).
Unlike the web search tool, this returns clean structured data instantly —
no delay because it's a local dictionary lookup, not a network call.

Data includes: eKigai, Tesla, Apple, Microsoft, OpenAI.
"""
import time
from utils.langfuse_client import lf

# ── Local company database ────────────────────────────────────────────────────
COMPANY_DB: dict[str, dict] = {
    "ekigai": {
        "name": "eKigai",
        "industry": "AI Business Development",
        "country": "UAE",
        "founded": 2024,
        "size": "Startup",
        "services": [
            "Custom LLM Agent Development",
            "AI Market Research",
            "Business Intelligence & Analytics",
            "LLM Observability (Langfuse)",
        ],
        "tech_stack": ["Python", "Gemini", "LangChain", "Langfuse", "FastAPI"],
        "target_market": "SMEs and enterprises in the Middle East",
    },
    "tesla": {
        "name": "Tesla, Inc.",
        "industry": "Electric Vehicles & Clean Energy",
        "country": "USA",
        "founded": 2003,
        "size": "Enterprise (140,000+ employees)",
        "services": [
            "Electric Vehicles (EV)",
            "Battery Energy Storage (Powerwall, Megapack)",
            "Solar Products (Solar Roof, Solar Panels)",
            "Full Self-Driving (FSD) Software",
            "Tesla Insurance",
        ],
        "tech_stack": ["Proprietary AI chips (Dojo)", "Python", "C++", "Autopilot AI"],
        "target_market": "Global consumer and commercial EV buyers",
    },
    "apple": {
        "name": "Apple Inc.",
        "industry": "Consumer Electronics & Software",
        "country": "USA",
        "founded": 1976,
        "size": "Enterprise (160,000+ employees)",
        "services": [
            "iPhone, Mac, iPad, Apple Watch, AirPods (hardware)",
            "iOS, macOS, watchOS (operating systems)",
            "App Store, Apple Music, iCloud (services)",
            "Apple Intelligence (on-device AI)",
            "Apple Pay, Apple TV+",
        ],
        "tech_stack": ["Swift", "Objective-C", "Metal", "Core ML", "Apple Silicon"],
        "target_market": "Global consumers and creative professionals",
    },
    "microsoft": {
        "name": "Microsoft Corporation",
        "industry": "Cloud Computing & Enterprise Software",
        "country": "USA",
        "founded": 1975,
        "size": "Enterprise (220,000+ employees)",
        "services": [
            "Azure Cloud Platform",
            "Microsoft 365 (Office, Teams, Outlook)",
            "GitHub (developer platform)",
            "Xbox & Gaming",
            "Microsoft Copilot (AI assistant)",
            "Dynamics 365 (ERP/CRM)",
        ],
        "tech_stack": ["C#", ".NET", "Azure", "TypeScript", "Python", "OpenAI GPT"],
        "target_market": "Enterprises, developers, and consumers worldwide",
    },
    "openai": {
        "name": "OpenAI",
        "industry": "Artificial Intelligence Research",
        "country": "USA",
        "founded": 2015,
        "size": "Scale-up (~3,000 employees)",
        "services": [
            "ChatGPT (consumer AI assistant)",
            "GPT-4 / GPT-4o API (developer platform)",
            "DALL-E (image generation)",
            "Sora (video generation)",
            "Whisper (speech-to-text)",
            "OpenAI Enterprise",
        ],
        "tech_stack": ["Python", "PyTorch", "CUDA", "Triton", "Kubernetes"],
        "target_market": "Developers, enterprises, and consumers globally",
    },
}

_NOT_FOUND = {
    "error": "Company not found in local database. Try: ekigai, tesla, apple, microsoft, openai"
}


def company_lookup(company_name: str) -> tuple[dict, int]:
    """
    Look up structured company data from the local database.
    Traced in Langfuse as a 'tool' observation.

    Args:
        company_name: Company to look up (e.g. "apple", "ekigai")
    Returns:
        (company_data dict, latency_ms)
    """
    t0 = time.time()

    with lf.start_as_current_observation(
        name="company-lookup-tool",
        as_type="tool",                          # displayed as Tool in Langfuse
        input={"company_name": company_name},
        metadata={"source": "local_db"},
    ) as obs:
        key = company_name.strip().lower()
        result = COMPANY_DB.get(key, _NOT_FOUND)

        latency_ms = round((time.time() - t0) * 1000)
        obs.update(
            output=result,
            metadata={"source": "local_db", "latency_ms": latency_ms, "found": "error" not in result},
        )

    return result, latency_ms
