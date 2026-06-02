# Project 2 — Langfuse Tool Tracing

Demonstrates how to trace a multi-step AI pipeline in Langfuse, where an external **tool** feeds context into two AI **agents**.

## Pipeline

```
User Question
     │
     ▼
[Tool]            company-lookup-tool   → fetches company info (simulated DB)
     │
     ▼
[Research Agent]  research-agent        → Gemini 2.5 Flash answers with context
     │
     ▼
[Summary Agent]   summary-agent         → Gemini 2.5 Flash condenses to bullets
```

Each step is individually traced in Langfuse. All three appear as children under one parent `tool-tracing-pipeline` trace per question.

## Project Structure

```
project2-langfuse-tool-tracing/
├── agents/
│   ├── research_agent.py   # Gemini-powered research with company context
│   └── summary_agent.py    # Gemini-powered bullet-point summarizer
├── tools/
│   └── company_lookup_tool.py  # Simulated company data lookup (traced as Tool)
├── utils/
│   └── langfuse_client.py  # Shared Langfuse client + trace metadata
├── main.py                 # Orchestrates the pipeline
└── requirements.txt
```

## Setup

Reuses the parent `langfuse-learning/venv/` — no separate venv needed.

Activate the venv from the repo root:
```bash
# Windows
..\venv\Scripts\activate

# Mac/Linux
source ../venv/bin/activate
```

## Run

```bash
cd project2-langfuse-tool-tracing
python main.py
```

Available companies: `apple`, `google`, `microsoft`, `ekigai`

Example:
```
Company name: apple
Your question: What is Apple's main revenue source?
```

## Langfuse Trace Structure

Each question produces one trace in Langfuse:

```
tool-tracing-pipeline  (agent)
├── company-lookup-tool  (tool)
├── research-agent       (generation)
└── summary-agent        (generation)
```
