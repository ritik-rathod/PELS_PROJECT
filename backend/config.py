import os
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV_PATH = os.path.join(BASE_DIR, ".env")

load_dotenv(dotenv_path=ENV_PATH)

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
MODEL_NAME = os.getenv("MODEL_NAME", "llama3-8b-8192")
USE_API = os.getenv("USE_API", "false").lower() == "true"


def get_active_api_key() -> str:
    if GROQ_API_KEY:
        return GROQ_API_KEY
    if OPENAI_API_KEY:
        return OPENAI_API_KEY
    return ""


def should_use_api() -> bool:
    return USE_API and bool(get_active_api_key())
print("USE_API =", USE_API)
print("GROQ_API_KEY =", GROQ_API_KEY[:10] if GROQ_API_KEY else "EMPTY")
print("MODEL_NAME =", MODEL_NAME)
