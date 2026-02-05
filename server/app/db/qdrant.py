from qdrant_client import QdrantClient
from app.config import get_settings

settings = get_settings()

def get_qdrant_client():
    # Helper to get Qdrant client
    # QDRANT_URL is like "http://qdrant:6333"
    return QdrantClient(url=settings.QDRANT_URL)
