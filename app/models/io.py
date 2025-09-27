# app/models/io.py
# (Pydantic models used across routes)

from pydantic import BaseModel

class Question(BaseModel):
    question: str

# For the /ask.py route
class SqlResult(BaseModel):
    mode: str
    sql: str | None = None
    columns: list[str] | None = None
    rows: list[list] | None = None
    answer: str | None = None  # fallback chat answer

# For the /smart_search.py route
class SmartSearchResult(BaseModel):
    property_id: int
    summary: str