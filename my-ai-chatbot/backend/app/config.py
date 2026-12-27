import os
from dotenv import load_dotenv
load_dotenv()
GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID", "")
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET", "")
GOOGLE_REDIRECT_URI = os.getenv("GOOGLE_REDIRECT_URI", "http://localhost:8000/auth/google/callback")
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")
TOKEN_ENCRYPTION_KEY = os.getenv("TOKEN_ENCRYPTION_KEY", "")
DATABASE_PATH = os.getenv("DATABASE_PATH", "./data/app.db")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434").rstrip("/")
HOSTED_AI_BASE_URL = os.getenv("HOSTED_AI_BASE_URL", "").rstrip("/")
HOSTED_AI_API_KEY = os.getenv("HOSTED_AI_API_KEY", "")
HOSTED_AI_MODEL = os.getenv("HOSTED_AI_MODEL", "")
