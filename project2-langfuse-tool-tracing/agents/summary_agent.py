"""
Summary Agent — condenses the research answer into bullet points using Gemini 2.5 Flash.
This is a stateless one-shot call (no chat history needed — it only summarizes).
Traced in Langfuse as a 'generation' observation.
"""
import os
import time
from google import genai
from google.genai import types
from utils.langfuse_client import lf

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

SYSTEM_PROMPT = (
    "You are a concise summarizer. Given detailed research output, "
    "extract the 3-5 most important points as brief bullet points. "
    "Each bullet should be a single clear sentence."
)


def summary_agent(research_output: str) -> tuple[str, int]:
    """
    Condense research output into bullet points.

    Args:
        research_output: The detailed answer from research_agent
    Returns:
        (summary, latency_ms)
    """
    t0 = time.time()

    with lf.start_as_current_observation(
        name="summary-agent",
        as_type="generation",                    # shows as a Generation in Langfuse
        input=research_output,
        model="gemini-2.5-flash",
        metadata={"agent": "summary"},
    ) as obs:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=research_output,
            config=types.GenerateContentConfig(system_instruction=SYSTEM_PROMPT),
        )
        summary = response.text
        latency_ms = round((time.time() - t0) * 1000)
        obs.update(output=summary, metadata={"agent": "summary", "latency_ms": latency_ms})

    return summary, latency_ms
