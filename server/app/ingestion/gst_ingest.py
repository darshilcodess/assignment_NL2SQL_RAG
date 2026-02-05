import os
import hashlib
from typing import List
from pypdf import PdfReader
from qdrant_client.http.models import PointStruct, VectorParams, Distance
from app.db.qdrant import get_qdrant_client
from app.config import get_settings
from openai import OpenAI

settings = get_settings()
client_ai = OpenAI(api_key=settings.OPENAI_API_KEY)

COLLECTION_NAME = "gst_docs"

def ensure_collection_exists():
    client = get_qdrant_client()
    collections = client.get_collections().collections
    exists = any(c.name == COLLECTION_NAME for c in collections)
    if not exists:
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(size=1536, distance=Distance.COSINE) # OpenAI text-embedding-3-small
        )

def get_embedding(text: str) -> List[float]:
    # Use OpenAI for embeddings
    response = client_ai.embeddings.create(
        input=text,
        model="text-embedding-3-small"
    )
    return response.data[0].embedding

def process_pdf(file_path: str):
    print(f"Processing {file_path}...")
    ensure_collection_exists()
    client = get_qdrant_client()
    
    try:
        reader = PdfReader(file_path)
        file_name = os.path.basename(file_path)
        
        points = []
        
        for i, page in enumerate(reader.pages):
            text = page.extract_text()
            if not text.strip():
                continue 
            
            # Simple chunking by page
            chunk_content = text
            chunk_id = hashlib.md5(f"{file_name}_{i}".encode()).hexdigest()
            
            embedding = get_embedding(chunk_content)
            
            points.append(PointStruct(
                id=chunk_id,
                vector=embedding,
                payload={
                    "document_name": file_name,
                    "page_number": i + 1,
                    "chunk_index": i,
                    "text": chunk_content
                }
            ))
            
        if points:
            client.upsert(
                collection_name=COLLECTION_NAME,
                points=points
            )
            print(f"Ingested {len(points)} chunks from {file_name}")
            
    except Exception as e:
        print(f"Error processing {file_path}: {e}")

def delete_doc_embeddings(file_name: str):
    from qdrant_client.http import models
    client = get_qdrant_client()
    client.delete(
        collection_name=COLLECTION_NAME,
        points_selector=models.Filter(
            must=[
                models.FieldCondition(
                    key="document_name",
                    match=models.MatchValue(value=file_name)
                )
            ]
        )
    )
    print(f"Deleted embeddings for {file_name}")
