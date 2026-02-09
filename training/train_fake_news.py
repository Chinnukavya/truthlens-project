import pandas as pd
import re
import joblib

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
from sklearn.utils import resample

# -------- NLP CLEANING ----------
def clean_text(text):
    text = str(text)  # Convert to string first
    text = text.lower()
    text = re.sub(r"http\S+", "", text)
    text = re.sub(r"[^a-zA-Z\s]", "", text)
    return text

# -------- LOAD DATA ----------
fake = pd.read_csv("data/fake.csv", encoding="latin-1")
true = pd.read_csv("data/true.csv", encoding="latin-1")

# Find the text column (it might be 'title', 'text', or first column)
text_column = fake.columns[0] if 'text' not in fake.columns else 'text'

print(f"Using column: {text_column}")
print(f"Fake articles: {len(fake)}")
print(f"True articles: {len(true)}")

# Label the data
fake["label"] = 1  # Fake news
true["label"] = 0  # Real news

# Combine the datasets
df = pd.concat([fake, true], ignore_index=True)

# Balance the dataset if needed
fake_df = df[df['label'] == 1]
real_df = df[df['label'] == 0]

# Downsample the majority class to balance
min_samples = min(len(fake_df), len(real_df))
fake_balanced = resample(fake_df, n_samples=min_samples, random_state=42)
real_balanced = resample(real_df, n_samples=min_samples, random_state=42)

df = pd.concat([fake_balanced, real_balanced], ignore_index=True)
print(f"\nBalanced dataset: {len(df)} total articles ({min_samples} fake, {min_samples} real)")

# Clean the text
df['cleaned_text'] = df[text_column].apply(clean_text)

# -------- SPLIT DATA ----------
X = df['cleaned_text']
y = df['label']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

# -------- VECTORIZE ----------
vectorizer = TfidfVectorizer(max_features=5000, ngram_range=(1, 2))  # Added bigrams
X_train_vec = vectorizer.fit_transform(X_train)
X_test_vec = vectorizer.transform(X_test)

# -------- TRAIN MODEL ----------
model = LogisticRegression(max_iter=1000, class_weight='balanced')  # Added class_weight
model.fit(X_train_vec, y_train)

# -------- EVALUATE ----------
y_pred = model.predict(X_test_vec)
accuracy = accuracy_score(y_test, y_pred)

print(f"\n{'='*60}")
print(f"Fake News Model Accuracy: {accuracy:.4f}")
print(f"{'='*60}")
print("\nClassification Report:")
print(classification_report(y_test, y_pred, target_names=['Real', 'Fake']))

# -------- SAVE MODEL ----------
joblib.dump(model, "models/fake_model.pkl")
joblib.dump(vectorizer, "models/fake_vectorizer.pkl")

print("\n✅ Fake news model and vectorizer saved!")