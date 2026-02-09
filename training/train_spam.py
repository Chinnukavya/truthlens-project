import pandas as pd
import re
import joblib

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report

# -------- NLP CLEANING ----------
def clean_text(text):
    text = str(text)
    text = text.lower()
    text = re.sub(r"http\S+", "", text)
    text = re.sub(r"[^a-zA-Z\s]", "", text)
    return text

# -------- LOAD DATA ----------
spam = pd.read_csv("data/spam.csv", encoding="latin-1")

# Keep only the important columns
spam = spam[['v1', 'v2']]
spam.columns = ['label', 'text']

# Convert labels to binary
spam['label'] = spam['label'].map({'ham': 0, 'spam': 1})

print(f"📧 SPAM DATASET:")
print(f"Total messages: {len(spam)}")
print(f"Spam: {len(spam[spam['label']==1])}")
print(f"Ham: {len(spam[spam['label']==0])}")

# Clean the text
spam['text'] = spam['text'].apply(clean_text)

# -------- SPLIT DATA ----------
X = spam['text']
y = spam['label']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

# -------- VECTORIZE ----------
vectorizer = TfidfVectorizer(max_features=3000, ngram_range=(1, 2))
X_train_vec = vectorizer.fit_transform(X_train)
X_test_vec = vectorizer.transform(X_test)

# -------- TRAIN MODEL ----------
model = LogisticRegression(max_iter=1000, class_weight='balanced', C=1.0)
model.fit(X_train_vec, y_train)

# -------- EVALUATE ----------
y_pred = model.predict(X_test_vec)
accuracy = accuracy_score(y_test, y_pred)

print(f"\n{'='*60}")
print(f"Spam Model Accuracy: {accuracy:.4f}")
print(f"{'='*60}")
print("\nClassification Report:")
print(classification_report(y_test, y_pred, target_names=['Ham', 'Spam']))

# -------- SAVE MODEL ----------
joblib.dump(model, "models/spam_model.pkl")
joblib.dump(vectorizer, "models/spam_vectorizer.pkl")

print("\n✅ Spam model and vectorizer saved!")