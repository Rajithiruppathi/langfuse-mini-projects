# Project 3 — Mini Market Research Agent

A fully traced, multi-agent market research pipeline built with **Gemini 2.5 Flash** and **Langfuse**.

---

## Architecture

```
User Input (company name + question)
         │
         ▼
┌─────────────────────────────────────────┐
│         market-research-pipeline        │  ← Langfuse parent span
│                                         │
│  [Tool]   web-search-tool               │  simulated web search (1s delay)
│      ↓                                  │
│  [Tool]   company-lookup-tool           │  local structured DB (instant)
│      ↓                                  │
│  [Agent]  research-agent                │  Gemini synthesizes a report
│      ↓                                  │
│  [Agent]  summary-agent                 │  Gemini condenses to bullets
│      ↓                                  │
│  [Agent]  evaluator-agent               │  Gemini scores quality
│                                         │
└─────────────────────────────────────────┘
         │
         ▼
  Final Output: Research + Summary + Evaluation + Timing
```

---

## Folder Structure

```
project3-market-research-agent/
├── agents/
│   ├── research_agent.py    # Gemini report generation with tool context
│   ├── summary_agent.py     # Gemini bullet-point summarizer
│   └── evaluator_agent.py   # Gemini quality scorer (Score: X/10)
│
├── tools/
│   ├── web_search_tool.py   # Mock web search (realistic results + 1s delay)
│   └── company_lookup.py    # Local DB with eKigai, Tesla, Apple, Microsoft, OpenAI
│
├── utils/
│   ├── langfuse_client.py   # Shared Langfuse client + trace metadata
│   └── timer.py             # TimingReport — collects and displays latencies
│
├── main.py                  # CLI orchestrator
├── requirements.txt
└── README.md
```

---

## Langfuse Trace Structure

Each question produces one trace in your Langfuse dashboard:

```
market-research-pipeline     (agent)
├── web-search-tool          (tool)       ← ~1000 ms (simulated)
├── company-lookup-tool      (tool)       ← <5 ms    (local DB)
├── research-agent           (generation) ← ~2000 ms
├── summary-agent            (generation) ← ~1000 ms
└── evaluator-agent          (evaluator)  ← ~500 ms
```

Every observation captures: `input`, `output`, `model`, `metadata`, `latency_ms`.

---

## Setup

This project reuses the parent `langfuse-learning/venv/` — no new environment needed.

### Activate the venv (from project root):

```bash
# Windows PowerShell
..\venv\Scripts\activate

# Mac / Linux
source ../venv/bin/activate
```

### Install dependencies (if needed):

```bash
pip install -r requirements.txt
```

---

## Run

```bash
cd project3-market-research-agent
python main.py
```

### Example session:

```
Company Name  : ekigai
Your Question : What is eKigai and what services do they offer?
```

### Expected output:

```
[ 1/5 ] Running Web Search Tool...
  ✓ Found web results for 'eKigai — AI-Powered Business Development'
[ 2/5 ] Running Company Lookup Tool...
  ✓ Found 'eKigai' in local database
[ 3/5 ] Running Research Agent (Gemini)...
  ✓ Research report generated (2145 ms)
[ 4/5 ] Running Summary Agent (Gemini)...
  ✓ Summary generated (1288 ms)
[ 5/5 ] Running Evaluator Agent (Gemini)...
  ✓ Evaluation complete (544 ms)

--- Research ---
(full structured report)

--- Summary ---
• eKigai is an AI consulting firm founded in 2024...
• ...

--- Evaluation ---
Score: 8/10
Strengths: ...
Missing Information: ...
Quality Assessment: ...

--- Timing ---
  Web Search Tool          : 1042 ms
  Company Lookup Tool      : 2 ms
  Research Agent           : 2145 ms
  Summary Agent            : 1288 ms
  Evaluator Agent          : 544 ms
  Total Pipeline           : 5021 ms
```

---

## Available Companies

| Key         | Company                   |
|-------------|---------------------------|
| `ekigai`    | eKigai (AI Consulting)    |
| `tesla`     | Tesla, Inc.               |
| `apple`     | Apple Inc.                |
| `microsoft` | Microsoft Corporation     |
| `openai`    | OpenAI                    |

---

## Environment Variables

Loaded automatically from `langfuse-learning/.env`:

| Variable              | Description                    |
|-----------------------|--------------------------------|
| `LANGFUSE_PUBLIC_KEY` | Langfuse project public key    |
| `LANGFUSE_SECRET_KEY` | Langfuse project secret key    |
| `LANGFUSE_BASE_URL`   | Langfuse host URL              |
| `GEMINI_API_KEY`      | Google Gemini API key          |
