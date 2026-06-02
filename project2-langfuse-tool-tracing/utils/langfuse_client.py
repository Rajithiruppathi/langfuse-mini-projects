"""
Shared Langfuse client for project2.
Loads environment variables from the parent langfuse-learning/.env file
so we don't need a separate .env per project.
"""
from pathlib import Path
from dotenv import load_dotenv
from langfuse import Langfuse

# This file lives at: project2-langfuse-tool-tracing/utils/langfuse_client.py
# parents[0] = utils/
# parents[1] = project2-langfuse-tool-tracing/
# parents[2] = langfuse-learning/   <-- where .env lives
_env_path = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(dotenv_path=_env_path)

# Langfuse auto-reads LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY, LANGFUSE_BASE_URL from env
lf = Langfuse()

# Shared trace metadata — shows up in Langfuse dashboard for every trace in this project
USER_ID = "raji"
TRACE_METADATA = {
    "company": "eKigai",
    "project": "project2-tool-tracing",
    "user_id": USER_ID,
}
