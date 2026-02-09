import pandas as pd
import re
import joblib
import numpy as np

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.utils import resample
from scipy.sparse import hstack

# -------- FEATURE ENGINEERING ----------
def extract_features(df, text_column='title'):
    """Extract features optimized for headlines/titles"""
    
    df['text_length'] = df[text_column].astype(str).str.len()
    df['word_count'] = df[text_column].astype(str).str.split().str.len()
    df['exclamation_count'] = df[text_column].astype(str).str.count('!')
    df['question_count'] = df[text_column].astype(str).str.count('\?')
    df['uppercase_ratio'] = df[text_column].apply(
        lambda x: sum(1 for c in str(x) if c.isupper()) / (len(str(x)) + 1)
    )
    df['all_caps_words'] = df[text_column].apply(
        lambda x: sum(1 for word in str(x).split() if word.isupper() and len(word) > 1)
    )
    
    # Clickbait/sensational indicators
    sensational_words = ['shocking', 'unbelievable', 'amazing', 'won\'t believe', 
                        'this is why', 'what happened', 'breaking', 'urgent',
                        'secret', 'truth', 'exposed', 'revealed']
    df['sensational_score'] = df[text_column].astype(str).str.lower().apply(
        lambda x: sum(word in x for word in sensational_words)
    )
    
    # Emotional language
    emotional_words = ['outrage', 'shocking', 'disgusting', 'unbelievable', 
                      'horrifying', 'amazing', 'incredible']
    df['emotional_score'] = df[text_column].astype(str).str.lower().apply(
        lambda x: sum(word in x for word in emotional_words)
    )
    
    return df

# -------- NLP CLEANING ----------
def clean_text(text):
    text = str(text)
    text = text.lower()
    text = re.sub(r"http\S+", "", text)
    text = re.sub(r"[^a-zA-Z\s]", "", text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

# -------- LOAD DATA ----------
print("=" * 70)
print("TRAINING FAKE NEWS DETECTOR ON TITLES/HEADLINES")
print("=" * 70)

fake = pd.read_csv("data/fake.csv", encoding="latin-1")
true = pd.read_csv("data/true.csv", encoding="latin-1")

print(f"\n✓ Fake articles: {len(fake)}")
print(f"✓ True articles: {len(true)}")

# Use TITLE column for headline classification
TEXT_COLUMN = 'title'
print(f"\n✓ Using column: '{TEXT_COLUMN}' (better for short text classification)")

# Drop missing values
fake = fake.dropna(subset=[TEXT_COLUMN])
true = true.dropna(subset=[TEXT_COLUMN])

# Label the data
fake["label"] = 1
true["label"] = 0

# Combine
df = pd.concat([fake, true], ignore_index=True)

print(f"\n✓ Combined dataset: {len(df)} articles")

# -------- FEATURE ENGINEERING ----------
print("\n" + "=" * 70)
print("EXTRACTING FEATURES...")
print("=" * 70)

df = extract_features(df, TEXT_COLUMN)

print("\n✓ Features extracted:")
print(f"  - Avg title length: {df['text_length'].mean():.0f} chars")
print(f"  - Avg word count: {df['word_count'].mean():.1f} words")
print(f"  - Avg exclamations: {df['exclamation_count'].mean():.2f}")
print(f"  - Avg sensational score: {df['sensational_score'].mean():.2f}")
print(f"  - Avg emotional score: {df['emotional_score'].mean():.2f}")

# -------- BALANCE DATASET ----------
print("\n" + "=" * 70)
print("BALANCING DATASET...")
print("=" * 70)

fake_df = df[df['label'] == 1]
real_df = df[df['label'] == 0]

min_samples = min(len(fake_df), len(real_df))
fake_balanced = resample(fake_df, n_samples=min_samples, random_state=42)
real_balanced = resample(real_df, n_samples=min_samples, random_state=42)

df = pd.concat([fake_balanced, real_balanced], ignore_index=True)
df = df.sample(frac=1, random_state=42).reset_index(drop=True)

print(f"\n✓ Balanced: {len(df)} titles ({min_samples} fake, {min_samples} real)")

# -------- CLEAN TEXT ----------
df['cleaned_text'] = df[TEXT_COLUMN].apply(clean_text)

# -------- PREPARE FEATURES ----------
feature_cols = ['text_length', 'word_count', 'exclamation_count', 
                'question_count', 'uppercase_ratio', 'all_caps_words',
                'sensational_score', 'emotional_score']

X_text = df['cleaned_text']
X_features = df[feature_cols].values
y = df['label'].values

X_train_text, X_test_text, X_train_feat, X_test_feat, y_train, y_test = train_test_split(
    X_text, X_features, y, test_size=0.2, random_state=42, stratify=y
)

print(f"\n✓ Training: {len(X_train_text)} | Test: {len(X_test_text)}")

# -------- VECTORIZE ----------
print("\n" + "=" * 70)
print("VECTORIZING...")
print("=" * 70)

vectorizer = TfidfVectorizer(
    max_features=3000,
    ngram_range=(1, 3),
    min_df=2,
    max_df=0.9,
    sublinear_tf=True
)

X_train_tfidf = vectorizer.fit_transform(X_train_text)
X_test_tfidf = vectorizer.transform(X_test_text)

X_train_combined = hstack([X_train_tfidf, X_train_feat])
X_test_combined = hstack([X_test_tfidf, X_test_feat])

print(f"\n✓ Total features: {X_train_combined.shape[1]}")

# -------- TRAIN WITH RANDOM FOREST ----------
print("\n" + "=" * 70)
print("TRAINING RANDOM FOREST MODEL...")
print("=" * 70)

model = RandomForestClassifier(
    n_estimators=200,
    max_depth=50,
    min_samples_split=5,
    min_samples_leaf=2,
    class_weight='balanced',
    random_state=42,
    n_jobs=-1
)

model.fit(X_train_combined, y_train)

print("\n✓ Model trained!")

# -------- EVALUATE ----------
print("\n" + "=" * 70)
print("EVALUATION RESULTS")
print("=" * 70)

y_pred = model.predict(X_test_combined)
accuracy = accuracy_score(y_test, y_pred)

print(f"\n🎯 Accuracy: {accuracy:.4f} ({accuracy*100:.2f}%)")
print("\n" + "=" * 70)
print("Classification Report:")
print("=" * 70)
print(classification_report(y_test, y_pred, target_names=['Real News', 'Fake News']))

cm = confusion_matrix(y_test, y_pred)
print("\nConfusion Matrix:")
print(f"                Predicted Real  Predicted Fake")
print(f"Actual Real     {cm[0][0]:14d}  {cm[0][1]:14d}")
print(f"Actual Fake     {cm[1][0]:14d}  {cm[1][1]:14d}")

# -------- SAVE ----------
print("\n" + "=" * 70)
print("SAVING MODEL...")
print("=" * 70)

joblib.dump(model, "models/fake_model.pkl")
joblib.dump(vectorizer, "models/fake_vectorizer.pkl")
joblib.dump(feature_cols, "models/fake_feature_cols.pkl")

print("\n✅ Saved successfully!")
print("=" * 70)