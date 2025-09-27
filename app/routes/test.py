from fastapi import APIRouter

router = APIRouter(prefix="/v1", tags=["test"])

@router.get("/ping")
def ping():
    return {"message": "pong"}