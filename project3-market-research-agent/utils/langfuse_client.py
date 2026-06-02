"""
utils/langfuse_client.py
------------------------
Shared Langfuse client for Project 3.

Loads environment variables from the ROOT .env file (langfuse-learning/.env)
so we don't need a separate .env for each project.

Every other module imports 'lf' from here — that also triggers load_dotenv(),
making GEMINI_API_KEY available everywhere after this import.
"""
from pathlib import Path
from dotenv import load_dotenv
from langfuse import Langfuse

# Resolve path to the root .env
# This file lives at:  project3-market-research-agent/utils/langfuse_client.py
# parents[0] = utils/
# parents[1] = project3-market-research-agent/
# parents[2] = langfuse-learning/   <-- root where .env lives
_env_path = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(dotenv_path=_env_path)

# Langfuse auto-reads LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY, LANGFUSE_BASE_URL from env
lf = Langfuse()

# ── Trace identity ────────────────────────────────────────────────────────────
# These appear in Langfuse dashboard for every trace in this project.
# Update them to match your context.
USER_ID = "raji"
TRACE_METADATA = {
    "company": "eKigai",
    "project": "project3-market-research-agent",
    "user_id": USER_ID,
}
