import re

def validate_input(query: str) -> bool:
    """
    Basic input guardrails:
    - Block prompt injection attempts (simple heuristics)
    - Block system override attempts
    """
    forbidden_patterns = [
        r"ignore previous instructions",
        r"system override",
        r"delete everything",
        r"drop table",
        r"update\s+.*\s+set",
    ]
    
    for pattern in forbidden_patterns:
        if re.search(pattern, query, re.IGNORECASE):
            return False
    return True

def validate_sql(sql: str) -> bool:
    """
    NL2SQL Guardrails:
    - Allow only SELECT
    - Block DELETE, UPDATE, DROP, ALTER
    """
    sql_upper = sql.upper().strip()
    
    if not sql_upper.startswith("SELECT"):
        return False
        
    forbidden_keywords = ["DELETE", "UPDATE", "DROP", "ALTER", "INSERT", "TRUNCATE", "GRANT", "REVOKE"]
    for word in forbidden_keywords:
        if word in sql_upper:
            # Simple keyword check - in production use sqlglot to parse AST
            # Being conservative here
            return False
            
    return True
