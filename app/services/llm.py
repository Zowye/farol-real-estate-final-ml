# app/services/llm.py
# (LangChain/OpenAI wrappers and prompts)

import os, json
from langchain_openai import ChatOpenAI
from langchain.schema import SystemMessage, HumanMessage

def _get_llm(model: str = "gpt-4o-mini", temperature: float = 0.0) -> ChatOpenAI:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY not set")
    return ChatOpenAI(openai_api_key=api_key, model=model, temperature=temperature)

def classify_intent(question: str) -> dict:
    """Route user question: 'real_estate' or 'other'."""
    llm = _get_llm()
    system_prompt = (
        "You are an intent router. "
        "Decide if the user's question is about a real estate system "
        "(properties, listings, photos, prices, addresses, owners, rentals, bookings, etc.). "
        "Return a compact JSON: "
        "{\"domain\":\"real_estate\"|\"other\",\"rewritten\":<concise version>}."
    )
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=question)
    ]
    resp = llm.invoke(messages).content
    try:
        data = json.loads(resp)
        if data.get("domain") in ("real_estate", "other"):
            return data
    except Exception:
        pass
    # Fallback
    return {"domain": "other", "rewritten": question}


def generate_sql(question: str, schema_snapshot: dict) -> str:
    """Ask LLM to produce a SINGLE safe SELECT based on the provided schema."""
    llm = _get_llm()
    schema_str = json.dumps(schema_snapshot)

    system_prompt = (
        "You are a SQL assistant for a real estate platform.\n"
        "You must translate user questions into SQL queries ONLY.\n\n"
        "Rules:\n"
        "1. Output ONLY a single SQL SELECT statement. No explanations, no comments.\n"
        "2. Use only tables and columns that exist in the provided schema.\n"
        "3. Never invent new tables or fields.\n"
        "4. Do NOT modify data (no INSERT/UPDATE/DELETE/DDL).\n"
        "5. Always include 'LIMIT 100' at the end.\n"
        "6. Prefer explicit table qualifiers if schema is provided.\n"
        "7. Respond ONLY with the SQL string — nothing else."
    )

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"Schema: {schema_str}\nQuestion: {question}")
    ]

    sql = llm.invoke(messages).content.strip()
    return sql
