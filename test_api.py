import requests
import json

BASE_URL = "http://localhost:5000/api"

print("=" * 70)
print("TESTING ENHANCED FAKE NEWS DETECTION API")
print("=" * 70)

# Test fake news
fake_text = "SHOCKING: Government hiding cure for cancer! Big Pharma doesn't want you to know!"

response = requests.post(f"{BASE_URL}/detect/fake-news", 
                        json={"text": fake_text},
                        headers={"Content-Type": "application/json"})

print(f"\nTest Input: {fake_text}\n")
print("Response:")
print(json.dumps(response.json(), indent=2))

print("\n" + "=" * 70)
print("TESTING SPAM DETECTION API")
print("=" * 70)

# Test spam
spam_text = "Congratulations! You won $1,000,000! Click here NOW to claim your prize!!!"

response = requests.post(f"{BASE_URL}/detect/spam",
                        json={"text": spam_text},
                        headers={"Content-Type": "application/json"})

print(f"\nTest Input: {spam_text}\n")
print("Response:")
print(json.dumps(response.json(), indent=2))