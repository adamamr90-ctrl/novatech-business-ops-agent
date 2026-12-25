from dotenv import load_dotenv
import os

load_dotenv()

def _get_secret(key: str, default: str = "") -> str:
    val = os.getenv(key)
    if val and val.strip():
        return val.strip()
    try:
        import streamlit as st
        if key in st.secrets:
            return str(st.secrets[key]).strip()
    except Exception:
        pass
    return default


GROQ_API_KEY = _get_secret("GROQ_API_KEY")

_raw_models = [
    _get_secret("GROQ_MODEL_1"),
    _get_secret("GROQ_MODEL_2"),
    _get_secret("GROQ_MODEL_3"),
]
GROQ_MODELS = [m for m in _raw_models if m] or [
    "openai/gpt-oss-20b",
    "qwen/qwen3.8-27b",
    "openai/gpt-oss-120b",
]

CHUNK_SIZE = 600
CHUNK_OVERLAP = 100

EMBEDDING_MODEL = "intfloat/multilingual-e5-small"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CHROMA_DIR = os.path.join(BASE_DIR, "chroma_db")
DB_PATH = os.path.join(BASE_DIR, "business.db")
POLICY_PATH = os.path.join(BASE_DIR, "data", "company_policy.md")

LAMBDA_MULT = .5
FETCH_K = 5
K = 2

MAX_ITERATIONS = 12
MAX_TOKENS = 512 

# Set HF_HUB_OFFLINE=1 in .env locally if you want to skip Hub checks after caching

def check_api_key():
    if GROQ_API_KEY:
        print("API key loaded successfully")
    else:
        print("API key not found")

if __name__ == "__main__":
    check_api_key()
