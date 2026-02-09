from fastapi import APIRouter
from pydantic import BaseModel
from app.services.verifier import verify_claim

router = APIRouter(prefix="/detect", tags=["Detection"])

class TextRequest(BaseModel):
    text: str

@router.post("/")
def detect_text(req: TextRequest):
    return verify_claim(req.text)
