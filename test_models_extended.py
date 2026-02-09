import sys
import os

current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from app.services.fake_news_service import detect_fake_news
from app.services.spam_service import detect_spam

print("=" * 60)
print("EXTENDED FAKE NEWS TESTING")
print("=" * 60)

test_news = [
    {
        "text": "BREAKING: Scientists discover aliens living on Mars and they speak English!",
        "expected": "fake"
    },
    {
        "text": "According to a new study published in Nature, researchers have found evidence of water on a distant exoplanet.",
        "expected": "real"
    },
    {
        "text": "You won't believe what this celebrity did! Doctors hate her!",
        "expected": "fake"
    },
    {
        "text": "The stock market closed higher today as investors reacted positively to economic data.",
        "expected": "real"
    },
    {
        "text": "SHOCKING: Government hiding cure for cancer! Big Pharma doesn't want you to know!",
        "expected": "fake"
    },
    {
        "text": "President delivers speech at international climate summit addressing global warming concerns.",
        "expected": "real"
    }
]

correct = 0
for i, item in enumerate(test_news, 1):
    result = detect_fake_news(item["text"])
    is_correct = "✅" if result["result"] == item["expected"] else "❌"
    if result["result"] == item["expected"]:
        correct += 1
    
    print(f"\nTest {i}: {is_correct}")
    print(f"Text: {item['text'][:80]}...")
    print(f"Expected: {item['expected']} | Got: {result['result']} ({result['confidence']:.2%} confidence)")

print(f"\n{'=' * 60}")
print(f"Accuracy: {correct}/{len(test_news)} ({correct/len(test_news)*100:.1f}%)")
print("=" * 60)

print("\n" + "=" * 60)
print("EXTENDED SPAM TESTING")
print("=" * 60)

test_spam = [
    {
        "text": "Congratulations! You won $1,000,000! Click here now to claim your prize!",
        "expected": "spam"
    },
    {
        "text": "Hey, are we still meeting for lunch tomorrow at 12pm?",
        "expected": "not spam"
    },
    {
        "text": "FREE iPhone! Limited time offer! Click now!!!",
        "expected": "spam"
    },
    {
        "text": "Can you pick up milk on your way home?",
        "expected": "not spam"
    },
    {
        "text": "URGENT: Your account will be suspended unless you verify now!",
        "expected": "spam"
    },
    {
        "text": "Meeting rescheduled to 3pm in conference room B",
        "expected": "not spam"
    }
]

correct = 0
for i, item in enumerate(test_spam, 1):
    result = detect_spam(item["text"])
    is_correct = "✅" if result["result"] == item["expected"] else "❌"
    if result["result"] == item["expected"]:
        correct += 1
    
    print(f"\nTest {i}: {is_correct}")
    print(f"Text: {item['text'][:80]}...")
    print(f"Expected: {item['expected']} | Got: {result['result']} ({result['confidence']:.2%} confidence)")

print(f"\n{'=' * 60}")
print(f"Accuracy: {correct}/{len(test_spam)} ({correct/len(test_spam)*100:.1f}%)")
print("=" * 60)