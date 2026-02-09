import sys
import os

current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from app.services.fake_news_service import detect_fake_news
from app.services.spam_service import detect_spam

print("=" * 60)
print("TESTING IMPROVED FAKE NEWS DETECTION")
print("=" * 60)

test_cases = [
    ("BREAKING: Scientists discover aliens living on Mars and they speak English!", "fake"),
    ("According to a new study published in Nature, researchers have found evidence of water on a distant exoplanet.", "real"),
    ("You won't believe what this celebrity did! Doctors hate her!", "fake"),
    ("The stock market closed higher today as investors reacted positively to economic data.", "real"),
    ("SHOCKING: Government hiding cure for cancer! Big Pharma doesn't want you to know!", "fake"),
    ("President delivers speech at international climate summit addressing global warming concerns.", "real"),
]

correct = 0
for text, expected in test_cases:
    result = detect_fake_news(text)
    is_correct = "✅" if result["result"] == expected else "❌"
    if result["result"] == expected:
        correct += 1
    
    print(f"\n{is_correct} Expected: {expected} | Got: {result['result']} ({result['confidence']:.2%})")
    print(f"Text: {text[:80]}...")

print(f"\n{'='*60}")
print(f"Accuracy: {correct}/{len(test_cases)} ({correct/len(test_cases)*100:.1f}%)")
print("=" * 60)