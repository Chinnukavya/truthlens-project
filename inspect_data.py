import pandas as pd

print("=" * 70)
print("INSPECTING FAKE NEWS DATA")
print("=" * 70)

# Load fake news
fake = pd.read_csv('data/fake.csv', encoding='latin-1')
print(f"\n📰 FAKE NEWS DATASET")
print(f"Columns: {fake.columns.tolist()}")
print(f"Number of rows: {len(fake)}")

print("\n--- Sample Fake Article ---")
for col in fake.columns[:5]:  # Show first 5 columns
    print(f"\n{col}:")
    print(str(fake.iloc[0][col])[:300])  # First 300 characters
    
print("\n" + "=" * 70)

# Load true news
true = pd.read_csv('data/true.csv', encoding='latin-1')
print(f"\n📰 TRUE NEWS DATASET")
print(f"Columns: {true.columns.tolist()}")
print(f"Number of rows: {len(true)}")

print("\n--- Sample True Article ---")
for col in true.columns[:5]:  # Show first 5 columns
    print(f"\n{col}:")
    print(str(true.iloc[0][col])[:300])  # First 300 characters

print("\n" + "=" * 70)

# Check text lengths
print("\n📏 TEXT LENGTH ANALYSIS")
text_col = fake.columns[0]  # Assuming first column has the text
print(f"\nUsing column: '{text_col}'")
print(f"Fake news - Min: {fake[text_col].astype(str).str.len().min()} chars")
print(f"Fake news - Max: {fake[text_col].astype(str).str.len().max()} chars")
print(f"Fake news - Average: {fake[text_col].astype(str).str.len().mean():.0f} chars")
print(f"\nTrue news - Min: {true[text_col].astype(str).str.len().min()} chars")
print(f"True news - Max: {true[text_col].astype(str).str.len().max()} chars")
print(f"True news - Average: {true[text_col].astype(str).str.len().mean():.0f} chars")

print("\n" + "=" * 70)