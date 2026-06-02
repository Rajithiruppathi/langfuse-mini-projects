"""
Project 2 — Langfuse Tool Tracing
===================================
Demonstrates how to trace a full multi-step AI pipeline in Langfuse:

  Step 1: company-lookup-tool  → simulated external API call  (traced as Tool)
  Step 2: research-agent       → Gemini answers with context  (traced as Generation)
  Step 3: summary-agent        → Gemini condenses the answer  (traced as Generation)

All steps are wrapped inside one parent 'tool-tracing-pipeline' agent span,
so you see a single trace per question in Langfuse with all three children underneath.

How to run (from inside project2-langfuse-tool-tracing/):
  python main.py

Available companies to try: apple, google, microsoft, ekigai
"""
from utils.langfuse_client import lf, TRACE_METADATA
from tools.company_lookup_tool import company_lookup_tool
from agents.research_agent import research_agent
from agents.summary_agent import summary_agent


def run_pipeline(company_name: str, question: str) -> None:
    """
    Runs the full pipeline: company lookup → research → summary.
    Wraps all three steps under one Langfuse agent span for a clean trace view.
    """
    print(f"\nCompany : {company_name}")
    print(f"Question: {question}\n")

    with lf.start_as_current_observation(
        name="tool-tracing-pipeline",
        as_type="agent",                         # parent span in Langfuse
        input={"company": company_name, "question": question},
        metadata=TRACE_METADATA,
    ) as pipeline:

        # --- Step 1: Tool ---
        company_data = company_lookup_tool(company_name)

        if "error" in company_data:
            print(f"[Tool] {company_data['error']}")
            pipeline.update(level="WARNING", status_message=company_data["error"])
            return

        print(f"[Tool]     Found: {company_data['name']} | {company_data['industry']}")

        # --- Step 2: Research Agent ---
        research, research_ms = research_agent(question, company_data)
        print(f"\n--- Research ({research_ms}ms) ---\n{research}")

        # --- Step 3: Summary Agent ---
        summary, summary_ms = summary_agent(research)
        print(f"\n--- Summary ({summary_ms}ms) ---\n{summary}")

        # Timing report
        slower = "research-agent" if research_ms > summary_ms else "summary-agent"
        print(f"\n[Timing] research={research_ms}ms  summary={summary_ms}ms  — {slower} was slower\n")

        pipeline.update(output=summary)


def run() -> None:
    print("=" * 50)
    print("  Project 2: Langfuse Tool Tracing")
    print("  Companies: apple | google | microsoft | ekigai")
    print("  Type 'quit' to exit")
    print("=" * 50)

    while True:
        company = input("\nCompany name: ").strip()
        if company.lower() in ("quit", "exit", "q"):
            break
        if not company:
            continue

        question = input("Your question: ").strip()
        if not question:
            continue

        try:
            run_pipeline(company, question)
        except Exception as e:
            print(f"Error: {e}")

    lf.flush()  # ensure all traces are sent to Langfuse before exit


if __name__ == "__main__":
    run()
