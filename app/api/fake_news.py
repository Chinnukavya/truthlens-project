from fastapi import APIRouter
from pydantic import BaseModel
from app.services.fake_news_service import detect_fake_news

router = APIRouter(prefix="/fake-news", tags=["Fake News Detection"])

class FakeNewsRequest(BaseModel):
    text: str

@router.post("/predict")
def predict_fake_news(req: FakeNewsRequest):
    return {
        "fake_news": detect_fake_news(req.text)
    }

