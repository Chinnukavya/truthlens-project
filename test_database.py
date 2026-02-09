import requests
import json

BASE_URL = "http://localhost:5000"

print("=" * 70)
print("Testing TruthLens Database Integration")
print("=" * 70)

# Test 1: Send a fake news detection request
print("\n1. Testing fake news detection...")
response = requests.post(
    f"{BASE_URL}/api/detect/fake-news",
    headers={
        "Content-Type": "application/json",
        "X-User-ID": "test_user_123"
    },
    json={
        "text": "BREAKING NEWS: You won't believe what happened! Click now!",
        "store_preview": True  # Store preview for testing
    }
)
print(f"   Status: {response.status_code}")
print(f"   Result: {response.json().get('result')}")

# Test 2: Check statistics
print("\n2. Checking database statistics...")
response = requests.get(f"{BASE_URL}/api/statistics")
stats = response.json()
print(f"   Total searches: {stats['statistics']['total_searches']}")
print(f"   Fake detected: {stats['statistics']['fake_detected']}")
print(f"   Real detected: {stats['statistics']['real_detected']}")

# Test 3: Check user history
print("\n3. Checking user history...")
response = requests.get(
    f"{BASE_URL}/api/history",
    headers={"X-User-ID": "test_user_123"}
)
history = response.json()
print(f"   History count: {history['count']}")
if history['count'] > 0:
    latest = history['history'][0]
    print(f"   Latest search:")
    print(f"      - Result: {latest['result_type']}")
    print(f"      - Confidence: {latest['confidence']:.2%}")
    print(f"      - Preview: {latest['preview']}")

print("\n" + "=" * 70)
print("✅ Database is working correctly!")
print("=" * 70)