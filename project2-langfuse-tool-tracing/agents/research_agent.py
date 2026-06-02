"""
Research Agent — answers a question about a company using Gemini 2.5 Flash.
Receives company context from company_lookup_tool and uses it to give grounded answers.
Traced in Langfuse as a 'generation' observation.
"""
import os
import time
from google import genai
from google.genai import types

# Importing lf also triggers load_dotenv(), so GEMINI_API_KEY is available after this line
from utils.langfuse_client import lf

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

SYSTEM_PROMPT = (
    "You are a thorough business research assistant. "
    "Use the provided company context to give accurate, detailed answers. "
    "Explain with examples and cite specific facts from the context when relevant."
)


def research_agent(question: str, company_context: dict) -> tuple[str, int]:
    """
    Answer a question using Gemini, enriched with company data from the lookup tool.

    Args:
        question: The user's research question
        company_context: Company data dict returned by company_lookup_tool
    Returns:
        (answer, latency_ms)
    """
    # Build a prompt that includes the structured company context
    context_str = "\n".join(f"  {k}: {v}" for k, v in company_context.items())
    full_prompt = f"Company Context:\n{context_str}\n\nQuestion: {question}"

    t0 = time.time()

    with lf.start_as_current_observation(
        name="research-agent",
        as_type="generation",                    # shows as a Generation in Langfuse
        input=full_prompt,
        model="gemini-2.5-flash",
        metadata={"agent": "research"},
    ) as obs:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=full_prompt,
            config=types.GenerateContentConfig(system_instruction=SYSTEM_PROMPT),
        )
        answer = response.text
        latency_ms = round((time.time() - t0) * 1000)
        obs.update(output=answer, metadata={"agent": "research", "latency_ms": latency_ms})

    return answer, latency_ms
