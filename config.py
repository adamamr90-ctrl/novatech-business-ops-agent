from dotenv import load_dotenv
import os

load_dotenv()

GROQ_API_KEY = (os.getenv("GROQ_API_KEY") or "").strip()

_raw_models = [
    os.getenv("GROQ_MODEL_1"),
    os.getenv("GROQ_MODEL_2"),
    os.getenv("GROQ_MODEL_3"),
]
GROQ_MODELS = [m.strip() for m in _raw_models if m and m.strip()]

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
