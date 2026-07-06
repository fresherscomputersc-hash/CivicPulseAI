import re
import json
from typing import Dict, Any, List
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.ai.groq_client import groq_client
from app.ai.prompts import TEXT_TO_SQL_SYSTEM_PROMPT, get_text_to_sql_prompt


def validate_read_only_sql(sql_query: str) -> bool:
    """Validate that the SQL query is strictly read-only and free of dangerous operations."""
    if not sql_query or not isinstance(sql_query, str):
        return False
        
    clean_sql = sql_query.strip().upper()
    if not clean_sql.startswith("SELECT") and not clean_sql.startswith("WITH"):
        return False

    forbidden_keywords = [
        "INSERT ", "UPDATE ", "DELETE ", "DROP ", "ALTER ", "TRUNCATE ",
        "CREATE ", "GRANT ", "REVOKE ", "EXEC ", "EXECUTE ", "pg_sleep",
        "COPY ", "VACUUM ", "EXPLAIN "
    ]
    for kw in forbidden_keywords:
        if kw in clean_sql:
            return False
            
    return True


def get_fallback_sql(question: str) -> Dict[str, str]:
    """Deterministic fallback SQL generator when LLM is offline or times out."""
    q_lower = question.lower()
    if "pothole" in q_lower:
        sql = "SELECT z.name as zone, COUNT(*) as count FROM complaints c JOIN zones z ON c.zone_id = z.zone_id WHERE c.category ILIKE 'Pothole' GROUP BY z.name ORDER BY count DESC;"
        exp = "Counts pothole complaints grouped by city zone."
    elif "urgency" in q_lower or "top" in q_lower or "severe" in q_lower:
        sql = "SELECT z.name as zone_name, AVG(c.urgency_score) as avg_urgency, COUNT(c.complaint_id) as total_open FROM complaints c JOIN zones z ON c.zone_id = z.zone_id WHERE c.status != 'Resolved' GROUP BY z.name ORDER BY avg_urgency DESC LIMIT 5;"
        exp = "Calculates average urgency and open count for unresolved complaints per zone, ranking top 5."
    elif "category" in q_lower or "breakdown" in q_lower or "type" in q_lower:
        sql = "SELECT category, COUNT(*) as count FROM complaints GROUP BY category ORDER BY count DESC;"
        exp = "Groups complaints by category and counts total volume."
    elif "emergency" in q_lower:
        sql = "SELECT z.name as zone, COUNT(*) as count FROM complaints c JOIN zones z ON c.zone_id = z.zone_id WHERE c.is_emergency = true AND c.status != 'Resolved' GROUP BY z.name;"
        exp = "Counts open emergency complaints per zone."
    else:
        sql = "SELECT status, COUNT(*) as count FROM complaints GROUP BY status;"
        exp = "Groups all complaints by status and shows total counts."

    return {"sql": sql, "explanation": f"[Fallback SQL] {exp}"}


async def generate_sql_from_question(question: str) -> Dict[str, str]:
    """Convert natural language question to read-only SQL query JSON via LLM or fallback."""
    user_prompt = get_text_to_sql_prompt(question)
    messages = [
        {"role": "system", "content": TEXT_TO_SQL_SYSTEM_PROMPT},
        {"role": "user", "content": user_prompt}
    ]

    llm_response = await groq_client.chat_completion(
        messages=messages,
        temperature=0.1,
        max_tokens=300,
        json_mode=True
    )

    if llm_response:
        try:
            data = json.loads(llm_response)
            sql_query = data.get("sql", "")
            if validate_read_only_sql(sql_query):
                return {
                    "sql": sql_query,
                    "explanation": data.get("explanation", "Generated via Llama-3.3-70B.")
                }
            else:
                print(f"Warning: Rejected non-read-only or unsafe SQL: {sql_query}")
        except Exception as e:
            print(f"Notice: Failed to parse text-to-sql JSON ({e}). Using fallback.")

    return get_fallback_sql(question)


def execute_read_only_sql(db: Session, sql_query: str) -> List[Dict[str, Any]]:
    """Safely execute a validated read-only SQL query and return results as list of dicts."""
    if not validate_read_only_sql(sql_query):
        raise ValueError("Invalid or unsafe SQL query blocked by read-only validator.")

    try:
        result = db.execute(text(sql_query))
        keys = result.keys()
        rows = result.fetchall()
        return [dict(zip(keys, row)) for row in rows]
    except Exception as e:
        db.rollback()
        raise RuntimeError(f"Database query execution failed: {e}")
