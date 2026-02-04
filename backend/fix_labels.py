import pandas as pd
import re

# ---------- Load legitimate URLs ----------
legit = pd.read_csv("legitimate.csv", header=None)

# Keep ONLY the last column (actual URL)
legit = legit.iloc[:, -1]
legit = legit.to_frame(name="url")

# Function to validate URL
def is_valid_url(url):
    url = str(url)
    return "." in url or url.startswith("http")

# Clean legitimate URLs
legit = legit[legit["url"].apply(is_valid_url)]

# Assign label 0
legit["label"] = 0


# ---------- Load phishing dataset ----------
phish = pd.read_csv("merged_dataset_balanced.csv")

# Ensure correct columns
phish = phish[["url", "label"]]

# Clean phishing URLs
phish = phish[phish["url"].apply(is_valid_url)]


# ---------- Merge both ----------
final_df = pd.concat([legit, phish], ignore_index=True)

# Shuffle dataset
final_df = final_df.sample(frac=1).reset_index(drop=True)

# Save final dataset
final_df.to_csv("final_dataset.csv", index=False)

print("Fixed dataset created successfully")
print(final_df["label"].value_counts())
