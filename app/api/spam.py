from fastapi import APIRouter
from pydantic import BaseModel
from app.services.spam_service import is_spam

router = APIRouter(prefix="/spam", tags=["Spam Detection"])

class SpamRequest(BaseModel):
    text: str

@router.post("/predict")
def predict_spam(req: SpamRequest):
    return {
        "spam": is_spam(req.text)
    }
