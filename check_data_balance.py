import pandas as pd

print("=" * 60)
print("CHECKING DATA BALANCE")
print("=" * 60)

# Check fake news data
fake = pd.read_csv("data/fake.csv", encoding="latin-1")
true = pd.read_csv("data/true.csv", encoding="latin-1")

print(f"\n📰 FAKE NEWS DATASET:")
print(f"Fake news articles: {len(fake)}")
print(f"True news articles: {len(true)}")
print(f"Total: {len(fake) + len(true)}")
print(f"Balance: {len(fake)/(len(fake)+len(true))*100:.1f}% fake, {len(true)/(len(fake)+len(true))*100:.1f}% real")

# Check spam data
spam = pd.read_csv("data/spam.csv", encoding="latin-1")
spam = spam[['v1', 'v2']]
spam.columns = ['label', 'text']

spam_count = len(spam[spam['label'] == 'spam'])
ham_count = len(spam[spam['label'] == 'ham'])

print(f"\n📧 SPAM DATASET:")
print(f"Spam messages: {spam_count}")
print(f"Ham messages: {ham_count}")
print(f"Total: {len(spam)}")
print(f"Balance: {spam_count/len(spam)*100:.1f}% spam, {ham_count/len(spam)*100:.1f}% ham")

# Check text length
print(f"\n📏 TEXT LENGTH ANALYSIS:")
print(f"Fake news avg length: {fake.iloc[:, 0].astype(str).str.len().mean():.0f} chars")
print(f"True news avg length: {true.iloc[:, 0].astype(str).str.len().mean():.0f} chars")
print(f"Spam avg length: {spam['text'].astype(str).str.len().mean():.0f} chars")

print("=" * 60)