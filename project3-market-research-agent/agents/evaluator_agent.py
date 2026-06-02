"""
agents/evaluator_agent.py
--------------------------
Evaluator Agent — reviews the summary and scores the quality of the research output.

This agent acts as a quality-control layer. It reads the summary and returns:
  - A score out of 10
  - Strengths of the summary
  - Missing information
  - Overall quality assessment

Traced in Langfuse as an 'evaluator' observation — a dedicated type for QA agents.
"""
import os
import time
from google import genai
from google.genai import types
from utils.langfuse_client import lf

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

SYSTEM_PROMPT = """You are a senior market research quality evaluator.
Review the provided research summary and evaluate its quality.

Format your output EXACTLY like this (keep the headings):

Score: X/10

Strengths:
• (What is done well)
• (Another strength)

Missing Information:
• (What key information is absent)
• (Another gap, if any)

Quality Assessment:
(2-3 sentences overall assessment of the summary's usefulness for business decisions)
"""


def evaluator_agent(summary: str) -> tuple[str, int]:
    """
    Evaluate the quality of a research summary.

    Args:
        summary: Bullet-point summary from summary_agent
    Returns:
        (evaluation_text, latency_ms)
    """
    t0 = time.time()

    with lf.start_as_current_observation(
        name="evaluator-agent",
        as_type="evaluator",                     # shown as Evaluator in Langfuse
        input=summary,
        model="gemini-2.5-flash",
        metadata={"agent": "evaluator"},
    ) as obs:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=summary,
            config=types.GenerateContentConfig(system_instruction=SYSTEM_PROMPT),
        )
        evaluation = response.text
        latency_ms = round((time.time() - t0) * 1000)
        obs.update(output=evaluation, metadata={"agent": "evaluator", "latency_ms": latency_ms})

    return evaluation, latency_ms
