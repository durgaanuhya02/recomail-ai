import os
from pathlib import Path
from dotenv import load_dotenv

# Always load .env from the backend/ directory, regardless of where uvicorn is launched
_env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=_env_path, override=True)

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "groq").lower()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash-lite")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama3-8b-8192")

REQUIRED_COLUMNS = {"customer_id", "name", "email", "purchase_history", "segment"}
VALID_SEGMENTS = {"budget", "mid", "premium"}

SEGMENT_TONE = {
    "budget": "friendly and value-focused",
    "mid": "balanced and informative",
    "premium": "exclusive and sophisticated",
}
