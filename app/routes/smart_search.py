from fastapi import APIRouter, HTTPException
from app.models.io import Question, SmartSearchResult
from app.services.sqlgen import answer_with_sql
from app.services.llm import _get_llm

router = APIRouter(prefix="/v1", tags=["smart-search"])

@router.post("/smart-search", response_model=SmartSearchResult)
def smart_search(payload: Question):
    try:
        sql, cols, rows = answer_with_sql(payload.question)
        if not rows:
            raise HTTPException(status_code=404, detail="No property found")

        # pega só o primeiro imóvel retornado
        property_data = dict(zip(cols, rows[0]))

        # chama LLM para gerar o resumo
        llm = _get_llm()
        prompt = (
            "Crie um resumo descritivo e amigável de um imóvel, "
            "usando as seguintes informações estruturadas:\n"
            f"{property_data}\n\n"
            "O resumo deve mencionar localização, preço, número de cômodos, "
            "amenities e outras informações relevantes."
        )
        summary = llm.invoke(prompt).content

        return SmartSearchResult(
            property_id=property_data.get("id"),
            summary=summary
        )
    except HTTPException as e:
        raise e
    except Exception as ex:
        # Só o inesperado vira 500
        raise HTTPException(status_code=500, detail=f"Smart search failed: {ex}")