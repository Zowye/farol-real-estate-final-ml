# app/services/sqlgen.py
# (Orchestration helpers: sql validation + end-to-end flow)

from app.services.db import fetch_schema_snapshot, execute_select
from app.services.llm import classify_intent, generate_sql
from app.utils.guards import is_safe_select

def answer_with_sql(question: str) -> tuple[str, list[str], list[list]]:
    """Full branch: get schema -> generate SQL -> validate -> execute."""
    intent = classify_intent(question)
    if intent["domain"] != "real_estate":
        raise ValueError("Not a real estate question")
    rewritten = intent.get("rewritten", question)

    snapshot = fetch_schema_snapshot()
    sql = generate_sql(rewritten, snapshot)

    if not is_safe_select(sql):
        raise ValueError("Unsafe or invalid SQL generated")

    cols, rows = execute_select(sql)
    return sql, cols, rows
