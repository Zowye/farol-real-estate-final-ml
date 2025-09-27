# app/routes/ask.py
from fastapi import APIRouter, HTTPException
from app.models.io import Question, SqlResult
from app.services.llm import _get_llm
from app.services.sqlgen import answer_with_sql

router = APIRouter(prefix="/v1", tags=["ask"])

@router.post("/ask", response_model=SqlResult)
def ask(payload: Question):
    """
    Branching:
    - If intent == real_estate: build schema snapshot -> LLM generates SQL -> validate -> execute -> return rows.
    - Else: simple chat completion answer.
    """
    try:
        sql, cols, rows = answer_with_sql(payload.question)
        return SqlResult(mode="sql", sql=sql, columns=cols, rows=rows)
    except ValueError:
        # Not a real-estate question -> fallback chat
        llm = _get_llm()
        answer = llm.invoke(payload.question).content
        return SqlResult(mode="chat", answer=answer)
    except Exception as ex:
        raise HTTPException(status_code=400, detail=f"Query pipeline failed: {ex}")
