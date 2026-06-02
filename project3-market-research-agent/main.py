"""
main.py — Project 3: Market Research Agent
==========================================
CLI application that runs a 5-step market research pipeline.

Pipeline flow:
  User Input
      ↓
  [Tool]      web_search_tool      — simulated web search
      ↓
  [Tool]      company_lookup       — local structured database
      ↓
  [Agent]     research_agent       — Gemini synthesizes a research report
      ↓
  [Agent]     summary_agent        — Gemini condenses to bullet points
      ↓
  [Agent]     evaluator_agent      — Gemini scores and evaluates quality
      ↓
  Final Output (Research + Summary + Evaluation + Timing)

Everything is traced in Langfuse under one parent 'market-research-pipeline' span.

How to run (from inside project3-market-research-agent/):
    python main.py

Available companies: apple | google | microsoft | openai | ekigai
"""
import time

from utils.langfuse_client import lf, TRACE_METADATA
from utils.timer import TimingReport

from tools.web_search_tool import web_search_tool
from tools.company_lookup import company_lookup

from agents.research_agent import research_agent
from agents.summary_agent import summary_agent
from agents.evaluator_agent import evaluator_agent


def run_pipeline(company_name: str, question: str) -> None:
    """
    Execute the full market research pipeline for a given company and question.
    All steps are traced under one parent Langfuse span.
    """
    print(f"\n{'='*55}")
    print(f"  Company : {company_name}")
    print(f"  Question: {question}")
    print(f"{'='*55}\n")

    # Timer collects individual step latencies for the final report
    timer = TimingReport()

    # Record total wall-clock start time
    t_total = time.time()

    # ── Parent Langfuse span wraps the entire pipeline ────────────────────────
    with lf.start_as_current_observation(
        name="market-research-pipeline",
        as_type="agent",
        input={"company": company_name, "question": question},
        metadata=TRACE_METADATA,
    ) as pipeline:

        # ── Step 1: Web Search Tool ───────────────────────────────────────────
        print("[ 1/5 ] Running Web Search Tool...")
        web_results, web_ms = web_search_tool(company_name)
        timer.add("Web Search Tool", web_ms)

        if "error" in web_results:
            print(f"  ✗ Web search failed: {web_results['error']}")
            pipeline.update(level="WARNING", status_message=web_results["error"])
            return

        print(f"  ✓ Found web results for '{web_results.get('title', company_name)}'")

        # ── Step 2: Company Lookup Tool ───────────────────────────────────────
        print("[ 2/5 ] Running Company Lookup Tool...")
        company_data, lookup_ms = company_lookup(company_name)
        timer.add("Company Lookup Tool", lookup_ms)

        if "error" in company_data:
            print(f"  ✗ Company lookup failed: {company_data['error']}")
            pipeline.update(level="WARNING", status_message=company_data["error"])
            return

        print(f"  ✓ Found '{company_data.get('name', company_name)}' in local database")

        # ── Step 3: Research Agent ────────────────────────────────────────────
        print("[ 3/5 ] Running Research Agent (Gemini)...")
        research, research_ms = research_agent(question, web_results, company_data)
        timer.add("Research Agent", research_ms)
        print(f"  ✓ Research report generated ({research_ms} ms)")

        # ── Step 4: Summary Agent ─────────────────────────────────────────────
        print("[ 4/5 ] Running Summary Agent (Gemini)...")
        summary, summary_ms = summary_agent(research)
        timer.add("Summary Agent", summary_ms)
        print(f"  ✓ Summary generated ({summary_ms} ms)")

        # ── Step 5: Evaluator Agent ───────────────────────────────────────────
        print("[ 5/5 ] Running Evaluator Agent (Gemini)...")
        evaluation, eval_ms = evaluator_agent(summary)
        timer.add("Evaluator Agent", eval_ms)
        print(f"  ✓ Evaluation complete ({eval_ms} ms)")

        # Record total pipeline time
        total_ms = round((time.time() - t_total) * 1000)
        timer.add("Total Pipeline", total_ms)

        # Update parent span with final output and total latency
        pipeline.update(output=evaluation, metadata={"total_latency_ms": total_ms})

    # ── Display Results ───────────────────────────────────────────────────────
    print(f"\n--- Research ---\n{research}")
    print(f"\n--- Summary ---\n{summary}")
    print(f"\n--- Evaluation ---\n{evaluation}")
    timer.display()


def run() -> None:
    """Main CLI loop — prompts user for company and question."""
    print("=" * 55)
    print("  Project 3: Mini Market Research Agent")
    print("  Powered by Gemini 2.5 Flash + Langfuse")
    print("")
    print("  Companies: apple | microsoft | openai | tesla | ekigai")
    print("  Type 'quit' to exit")
    print("=" * 55)

    while True:
        print()
        company = input("Company Name : ").strip()
        if company.lower() in ("quit", "exit", "q"):
            print("Goodbye!")
            break
        if not company:
            continue

        question = input("Your Question : ").strip()
        if not question:
            continue

        try:
            run_pipeline(company, question)
        except Exception as e:
            print(f"\nError: {e}")

    # Flush ensures all Langfuse traces are sent before the process exits
    lf.flush()


if __name__ == "__main__":
    run()
