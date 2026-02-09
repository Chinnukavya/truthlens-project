from app.services.spam_service import spam_score
from app.services.fake_news_service import is_fake_news

SPAM_THRESHOLD = 0.75  # strict

def verify_claim(text: str):
    score = spam_score(text)

    if score >= SPAM_THRESHOLD:
        return {
            "spam": True,
            "spam_score": round(score, 2),
            "fake_news": None,
            "message": "High confidence spam detected"
        }

    fake = is_fake_news(text)

    return {
        "spam": False,
        "spam_score": round(score, 2),
        "fake_news": fake,
        "message": "Fake news analysis completed"
    }

