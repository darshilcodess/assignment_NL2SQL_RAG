from pydantic_settings import BaseSettings
from functools import lru_cache
from pathlib import Path

# Get the project root directory (two levels up from this file)
PROJECT_ROOT = Path(__file__).parent.parent.parent
ENV_FILE = PROJECT_ROOT / ".env"

class Settings(BaseSettings):
    DATABASE_URL: str
    QDRANT_URL: str
    OPENAI_API_KEY: str
    GST_DOCS_PATH: str = "./gst_docs"

    class Config:
        env_file = str(ENV_FILE)
        env_file_encoding = 'utf-8'
        extra = 'ignore'  # Ignore extra fields like POSTGRES_USER, etc.

@lru_cache()
def get_settings():
    return Settings()
