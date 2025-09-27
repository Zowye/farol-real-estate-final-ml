# app/main.py
from fastapi import FastAPI

# Import routers
from app.routes.ask import router as ask_router
from app.routes.db import router as db_router
from app.routes.smart_search import router as smart_router
from app.routes.test import router as test_router
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="ML Service", version="0.2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(ask_router)
app.include_router(db_router)
app.include_router(smart_router)
app.include_router(test_router)

@app.get("/")
def root():
    return {"message": "ML Service up"}
