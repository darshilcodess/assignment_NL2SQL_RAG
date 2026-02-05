from sqlalchemy import text
from app.db.session import get_db
from app.services.guardrails import validate_sql
from app.config import get_settings
from openai import OpenAI

settings = get_settings()
client_ai = OpenAI(api_key=settings.OPENAI_API_KEY)

def execute_sql_query(query: str):
    # Get DB session
    db = next(get_db())
    try:
        with open("app/prompts/nl2sql.txt", "r") as f:
            template = f.read()
            
        prompt = template.format(query=query)
        
        response = client_ai.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "You are a PostgreSQL expert."},
                {"role": "user", "content": prompt}
            ],
            temperature=0
        )
        
        sql_query = response.choices[0].message.content.replace("```sql", "").replace("```", "").strip()
        
        # Guardrails
        if not validate_sql(sql_query):
            return "Security Alert: Generated SQL query violates safety policies (e.g. non-SELECT statement)."
            
        # Execution
        result = db.execute(text(sql_query))
        rows = result.fetchall()
        
        if not rows:
            return "No data found matching your criteria."
            
        return str(rows)
        
    except Exception as e:
        return f"Error processing invoice query: {e}"
