from app.services.rag_service import get_rag_response
from app.services.nl2sql_service import execute_sql_query
from app.services.guardrails import validate_input
from app.config import get_settings
from openai import OpenAI

settings = get_settings()
client_ai = OpenAI(api_key=settings.OPENAI_API_KEY)

def orchestrate_query(user_query: str):
    # 0. Input Guardrails
    if not validate_input(user_query):
        return "I cannot process your request because it looks like a system override or unsafe query."

    # 1. Intent Classification
    with open("app/prompts/intent_classification.txt", "r") as f:
        template = f.read()
        
    prompt = template.format(query=user_query)
    
    response = client_ai.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": "You are an expert intent classifier."},
            {"role": "user", "content": prompt}
        ],
        temperature=0
    )
    
    intent = response.choices[0].message.content.strip().upper()
    print("="*45)
    print(f"Detected Intent: {intent}")
    print("="*45)
    
    if "RAG" in intent and "NL2SQL" not in intent:
        return get_rag_response(user_query)
    elif "NL2SQL" in intent and "RAG" not in intent:
        return execute_sql_query(user_query)
    elif "HYBRID" in intent:
        rag_ans = get_rag_response(user_query)
        sql_ans = execute_sql_query(user_query)
        
        # Merge via LLM
        merge_prompt = f"""
        User Query: {user_query}
        
        Knowledge Base Info: {rag_ans}
        
        Database Info: {sql_ans}
        
        Synthesize these into a single helpful answer.
        """
        
        final_resp = client_ai.chat.completions.create(
            model="gpt-4o",
            messages=[
                 {"role": "system", "content": "You are a helpful assistant."},
                 {"role": "user", "content": merge_prompt}
            ]
        )
        return final_resp.choices[0].message.content
        
    else:
        return get_rag_response(user_query)
