import os
from dotenv import load_dotenv
from langfuse import Langfuse
from google import genai
from google.genai import types

load_dotenv()

lf = Langfuse()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# Trace identity — update these to match your context
USER_ID = "raji"
TRACE_METADATA = {
    "company": "eKigai",
    "agent": "research_summary_pipeline",
    "user_id": USER_ID,
}

RESEARCH_SYSTEM_PROMPT = (
    "You are a thorough AI research assistant. Answer questions with accurate, detailed information. "
    "Explain concepts with examples, cite key facts, and acknowledge uncertainty when unsure."
)

SUMMARY_SYSTEM_PROMPT = (
    "You are a concise summarizer. Given a detailed research answer, extract the 3-5 most important "
    "points as brief bullet points. Be crisp — each bullet should be one sentence."
)


def research_agent(chat: genai.chats.Chat, question: str) -> str:
    with lf.start_as_current_observation(
        name="research-agent",
        as_type="generation",
        input=question,
        model="gemini-2.5-flash",
        metadata={"agent": "research"},
    ) as obs:
        resp = chat.send_message(question)
        answer = resp.text
        obs.update(output=answer)
        return answer


def summary_agent(research_output: str) -> str:
    with lf.start_as_current_observation(
        name="summary-agent",
        as_type="generation",
        input=research_output,
        model="gemini-2.5-flash",
        metadata={"agent": "summary"},
    ) as obs:
        resp = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=research_output,
            config=types.GenerateContentConfig(
                system_instruction=SUMMARY_SYSTEM_PROMPT
            ),
        )
        summary = resp.text
        obs.update(output=summary)
        return summary


def run_pipeline(chat: genai.chats.Chat, question: str) -> tuple[str, str]:
    with lf.start_as_current_observation(
        name="research-pipeline",
        as_type="agent",
        input=question,
        metadata=TRACE_METADATA,
    ) as pipeline:
        research = research_agent(chat, question)
        summary = summary_agent(research)
        pipeline.update(output=summary)
    return research, summary


def run_assistant():
    chat = client.chats.create(
        model="gemini-2.5-flash",
        config=types.GenerateContentConfig(system_instruction=RESEARCH_SYSTEM_PROMPT),
    )

    print("AI Research Assistant — ask anything. Type 'quit' to exit.\n")

    while True:
        question = input("You: ").strip()
        if not question:
            continue
        if question.lower() in ("quit", "exit", "q"):
            break

        try:
            research, summary = run_pipeline(chat, question)
        except Exception as e:
            print(f"Error: {e}")
            continue

        print(f"\n--- Research ---\n{research}")
        print(f"\n--- Summary ---\n{summary}\n")

    lf.flush()


if __name__ == "__main__":
    run_assistant()
