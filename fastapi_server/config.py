import os
from dotenv import load_dotenv

load_dotenv()
load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))

LLM_API_KEY = os.getenv("LLM_API_KEY", "")
MONGO_URI = os.getenv(
    "MONGO_URI",
    "mongodb+srv://tracknowapp:T8tn1y04auLc0Dzt@cluster0.ho6x3.mongodb.net/LedgerBankingAIPlatform?retryWrites=true&w=majority"
)
PORT = int(os.getenv("PORT", "5842"))
RAG_CONFIDENCE_THRESHOLD = float(os.getenv("RAG_CONFIDENCE_THRESHOLD", "0.6"))
CHROMA_DATA_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "chroma_data"))

# Ollama Endpoint Configuration
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "https://laugh-investigators-defend-fraction.trycloudflare.com")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1:latest")
OLLAMA_EMBED_MODEL = os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text:latest")
