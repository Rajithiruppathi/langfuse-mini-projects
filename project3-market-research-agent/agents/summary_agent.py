"""
agents/summary_agent.py
-----------------------
Summary Agent — condenses the research report into 3-5 bullet points using Gemini 2.5 Flash.

This is a stateless one-shot call: it receives the full research report and
returns a concise bullet-point summary. No chat history is needed here.
"""
import os
import time
from google import genai
from google.genai import types
from utils.langfuse_client import lf

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

SYSTEM_PROMPT = """You are a concise business summarizer.
Given a detailed research report, extract the 3-5 most important points.

Format your output exactly like this:

• (First key point — one sentence)
• (Second key point — one sentence)
• (Third key point — one sentence)
• (Fourth key point — one sentence, if applicable)
• (Fifth key point — one sentence, if applicable)

Be specific, factual, and concise. Each bullet must be a single clear sentence."""


def summary_agent(research_report: str) -> tuple[str, int]:
    """
    Summarize a research report into bullet points.

    Args:
        research_report: Full text output from research_agent
    Returns:
        (summary, latency_ms)
    """
    t0 = time.time()

    with lf.start_as_current_observation(
        name="summary-agent",
        as_type="generation",                    # shown as Generation in Langfuse
        input=research_report,
        model="gemini-2.5-flash",
        metadata={"agent": "summary"},
    ) as obs:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=research_report,
            config=types.GenerateContentConfig(system_instruction=SYSTEM_PROMPT),
        )
        summary = response.text
        latency_ms = round((time.time() - t0) * 1000)
        obs.update(output=summary, metadata={"agent": "summary", "latency_ms": latency_ms})

    return summary, latency_ms
