# app/routes/db.py
from fastapi import APIRouter
from app.services.db import fetch_schema_snapshot

router = APIRouter(prefix="/db", tags=["db"])

@router.get("/schema")
def db_schema():
    # You can pass include_schemas=["public"] if you want to restrict
    snap = fetch_schema_snapshot()
    return snap
