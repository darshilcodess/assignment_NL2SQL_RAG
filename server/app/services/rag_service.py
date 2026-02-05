from app.db.qdrant import get_qdrant_client
from app.ingestion.gst_ingest import get_embedding, COLLECTION_NAME
from app.config import get_settings
from openai import OpenAI

settings = get_settings()
client_ai = OpenAI(api_key=settings.OPENAI_API_KEY)

def get_rag_response(query: str):
    # 1. Embed query
    query_vector = get_embedding(query)
    
    # 2. Retrieve from Qdrant
    client = get_qdrant_client()
    print(f"DEBUG: Qdrant Client Methods: {dir(client)}")
    search_result = client.search(
        collection_name=COLLECTION_NAME,
        query_vector=query_vector,
        limit=5
    )
    
    if not search_result:
        return "I cannot find this information in the provided GST documents."
        
    # 3. Construct Context
    context_text = "\n\n".join([hit.payload['text'] for hit in search_result])
    
    # 4. Generate Answer via LLM
    with open("app/prompts/rag_answering.txt", "r") as f:
        template = f.read()
        
    prompt = template.format(context=context_text, query=query)
    
    response = client_ai.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": "You are a helpful GST assistant."},
            {"role": "user", "content": prompt}
        ]
    )
    
    return response.choices[0].message.content
