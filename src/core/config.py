"""
Core configuration and environment settings.
"""

import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    """Application settings loaded from environment variables."""

    # Google Gemini Settings
    GOOGLE_API_KEY: str = os.getenv("GOOGLE_API_KEY", "")
    
    # Database Settings (XAMPP Default)
    DATABASE_URL: str = os.getenv("DATABASE_URL", "mysql+aiomysql://root:@127.0.0.1:3306/adaptive_rag_db")
    
    # Search Tool Settings

    
    # Vector DB (Qdrant) Settings
    QDRANT_URL = os.getenv("QDRANT_URL")
    QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")
    CODE_COLLECTION = os.getenv("QDRANT_CODE_COLLECTION", "codebase")
    DOCS_COLLECTION = os.getenv("QDRANT_DOCS_COLLECTION", "guidelines")

settings = Settings()

# Set env variables for LangChain integrations
os.environ["GOOGLE_API_KEY"] = settings.GOOGLE_API_KEY
os.environ["DATABASE_URL"] = settings.DATABASE_URL