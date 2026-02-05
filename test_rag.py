"""
Standalone Test Script for RAG Agent

This script tests the RAG agent in isolation by:
1. Connecting to Qdrant vector database
2. Checking for existing GST document embeddings
3. Sending natural language queries
4. Retrieving context and generating answers via GPT-4o

Prerequisites:
- Qdrant running (docker-compose up qdrant)
- GST PDFs in gst_docs/ folder (auto-ingested by watchdog)
- Environment variables set in .env file
- OpenAI API key configured
"""

import sys
import os
from pathlib import Path

# Add server directory to path
server_path = Path(__file__).parent / "server"
sys.path.insert(0, str(server_path))

from app.services.rag_service import get_rag_response
from app.db.qdrant import get_qdrant_client
from app.ingestion.gst_ingest import COLLECTION_NAME, ensure_collection_exists, process_pdf

def check_qdrant_connection():
    """Verify Qdrant is accessible"""
    print("🔌 Checking Qdrant connection...")
    try:
        client = get_qdrant_client()
        collections = client.get_collections()
        print(f"✅ Connected to Qdrant! Found {len(collections.collections)} collection(s)")
        return True
    except Exception as e:
        print(f"❌ Cannot connect to Qdrant: {e}")
        print("   Make sure Qdrant is running: docker-compose up qdrant")
        return False

def check_collection_status():
    """Check if GST documents collection exists and has data"""
    print(f"\n📚 Checking '{COLLECTION_NAME}' collection...")
    
    try:
        client = get_qdrant_client()
        
        # Check if collection exists
        collections = client.get_collections().collections
        collection_exists = any(c.name == COLLECTION_NAME for c in collections)
        
        if not collection_exists:
            print(f"⚠️  Collection '{COLLECTION_NAME}' does not exist")
            print("   Creating collection...")
            ensure_collection_exists()
            print(f"✅ Collection '{COLLECTION_NAME}' created")
            return 0
        
        # Get collection info
        collection_info = client.get_collection(COLLECTION_NAME)
        point_count = collection_info.points_count
        
        print(f"✅ Collection exists with {point_count} document chunks")
        
        if point_count == 0:
            print("⚠️  No documents found in collection")
            print("   Add PDFs to gst_docs/ folder or run manual ingestion")
        
        return point_count
        
    except Exception as e:
        print(f"❌ Error checking collection: {e}")
        return 0

def ingest_sample_docs():
    """Check for PDFs in gst_docs and offer to ingest them"""
    gst_docs_path = Path(__file__).parent / "gst_docs"
    
    if not gst_docs_path.exists():
        print(f"\n⚠️  Directory 'gst_docs' not found")
        print("   Create it and add GST PDF documents for testing")
        return
    
    pdf_files = list(gst_docs_path.glob("*.pdf"))
    
    if not pdf_files:
        print(f"\n⚠️  No PDF files found in gst_docs/")
        print("   Add GST PDF documents to test the RAG agent")
        return
    
    print(f"\n📄 Found {len(pdf_files)} PDF file(s) in gst_docs/:")
    for pdf in pdf_files:
        print(f"   - {pdf.name}")
    
    print("\n🔄 Ingesting PDFs into Qdrant...")
    for pdf in pdf_files:
        try:
            process_pdf(str(pdf))
        except Exception as e:
            print(f"❌ Error processing {pdf.name}: {e}")

def test_rag_queries():
    """Test various RAG queries about GST"""
    
    test_queries = [
        "What is GST?",
        "What are the different types of GST in India?",
        "What is the GST rate for services?",
        "Explain input tax credit",
        "What are the GST filing deadlines?",
        "Who needs to register for GST?",
        "What is CGST and SGST?",
        "What is reverse charge mechanism in GST?",
    ]
    
    print("\n🧪 Testing RAG Agent")
    print("=" * 80)
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n📝 Test {i}/{len(test_queries)}")
        print(f"Query: {query}")
        print("-" * 80)
        
        try:
            answer = get_rag_response(query)
            print(f"✅ Answer:\n{answer}")
        except Exception as e:
            print(f"❌ Error: {e}")
        
        print()
    
    print("=" * 80)
    print("✅ RAG Testing Complete!\n")

def test_retrieval_only():
    """Test just the retrieval part without LLM generation"""
    print("\n🔍 Testing Document Retrieval (without LLM)")
    print("-" * 80)
    
    try:
        from app.ingestion.gst_ingest import get_embedding
        
        query = "What is GST?"
        print(f"Query: {query}\n")
        
        # Get embedding
        query_vector = get_embedding(query)
        print(f"✅ Generated embedding (dimension: {len(query_vector)})")
        
        # Search Qdrant
        client = get_qdrant_client()
        search_result = client.search(
            collection_name=COLLECTION_NAME,
            query_vector=query_vector,
            limit=3
        )
        
        print(f"✅ Retrieved {len(search_result)} relevant chunks:\n")
        
        for i, hit in enumerate(search_result, 1):
            print(f"Chunk {i} (Score: {hit.score:.4f}):")
            print(f"Document: {hit.payload.get('document_name', 'Unknown')}")
            print(f"Page: {hit.payload.get('page_number', 'Unknown')}")
            print(f"Text Preview: {hit.payload.get('text', '')[:200]}...")
            print()
        
    except Exception as e:
        print(f"❌ Error: {e}")

def main():
    """Main test runner"""
    print("\n" + "=" * 80)
    print("🚀 RAG Agent Standalone Test Suite")
    print("=" * 80 + "\n")
    
    # Step 1: Check Qdrant connection
    if not check_qdrant_connection():
        return
    
    # Step 2: Check collection status
    point_count = check_collection_status()
    
    # Step 3: Ingest documents if needed
    if point_count == 0:
        ingest_sample_docs()
        point_count = check_collection_status()
    
    # Step 4: Test retrieval only
    if point_count > 0:
        test_retrieval_only()
    
    # Step 5: Run full RAG tests
    if point_count > 0:
        test_rag_queries()
    else:
        print("\n⚠️  Skipping RAG tests - no documents in collection")
        print("   Add PDFs to gst_docs/ and run this script again")
    
    print("\n🎉 All tests completed!")
    print("=" * 80 + "\n")

if __name__ == "__main__":
    main()
