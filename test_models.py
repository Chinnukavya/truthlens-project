import sys
import os

# Get the absolute path of the current file's directory
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

# Import from app folder instead of services
try:
    from app.services.fake_news_service import detect_fake_news
    from app.services.spam_service import detect_spam
    print("✅ Imports successful!\n")
except ImportError as e:
    print(f"❌ Import error: {e}")
    exit()

print("=" * 50)
print("TESTING FAKE NEWS DETECTION")
print("=" * 50)

# Test 1: Likely fake news
news1 = "BREAKING: Scientists discover aliens living on Mars and they speak English!"
result1 = detect_fake_news(news1)
print(f"\nText: {news1}")
print(f"Result: {result1['result']}")
print(f"Confidence: {result1['confidence']:.2%}")

# Test 2: Likely real news
news2 = "The Federal Reserve announced interest rate changes following economic data analysis."
result2 = detect_fake_news(news2)
print(f"\nText: {news2}")
print(f"Result: {result2['result']}")
print(f"Confidence: {result2['confidence']:.2%}")

print("\n" + "=" * 50)
print("TESTING SPAM DETECTION")
print("=" * 50)

# Test 3: Likely spam
spam1 = "Congratulations! You won $1,000,000! Click here now to claim your prize!"
result3 = detect_spam(spam1)
print(f"\nText: {spam1}")
print(f"Result: {result3['result']}")
print(f"Confidence: {result3['confidence']:.2%}")

# Test 4: Likely not spam
spam2 = "Hey, are we still meeting for lunch tomorrow at 12pm?"
result4 = detect_spam(spam2)
print(f"\nText: {spam2}")
print(f"Result: {result4['result']}")
print(f"Confidence: {result4['confidence']:.2%}")

print("\n" + "=" * 50)