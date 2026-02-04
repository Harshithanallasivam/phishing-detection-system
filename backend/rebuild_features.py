import pandas as pd

# -------------------------------
# LOAD WITH SAMPLE LIMIT
# -------------------------------
MAX_SAMPLES = 100000   # <-- enough for final year project

phish = pd.read_csv("phishing.csv", header=None, names=["url"], nrows=MAX_SAMPLES)
phish["label"] = 1

legit = pd.read_csv("legitimate.csv", header=None, names=["url"], nrows=MAX_SAMPLES)
legit["label"] = 0

data = pd.concat([phish, legit], ignore_index=True)

print("Loaded samples:", len(data))

# -------------------------------
# FAST FEATURE EXTRACTION
# -------------------------------
data["url_length"] = data["url"].str.len()
data["dot_count"] = data["url"].str.count(r"\.")
data["digit_count"] = data["url"].str.count(r"\d")
data["has_at"] = data["url"].str.contains("@").astype(int)
data["has_hyphen"] = data["url"].str.contains("-").astype(int)

suspicious_words = ["login", "secure", "verify", "update", "account"]
data["suspicious_word_count"] = data["url"].str.lower().apply(
    lambda x: sum(word in x for word in suspicious_words)
)

# -------------------------------
# FINAL DATASET
# -------------------------------
final_df = data[
    [
        "url_length",
        "dot_count",
        "digit_count",
        "has_at",
        "has_hyphen",
        "suspicious_word_count",
        "label",
    ]
]

final_df.to_csv("final_dataset.csv", index=False)

print("✅ final_dataset.csv created")
print(final_df.head())
