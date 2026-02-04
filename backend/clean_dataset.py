import pandas as pd
import re

# Load dataset
df = pd.read_csv("merged_dataset_balanced.csv")

# Function to check valid URL-like string
def is_valid_url(url):
    url = str(url)
    # must contain at least a dot or http
    if re.search(r"\.", url) or url.startswith("http"):
        return True
    return False

# Apply cleaning
df = df[df["url"].apply(is_valid_url)]

# Save cleaned dataset
df.to_csv("final_dataset.csv", index=False)

print("Cleaning done")
print(df.head())
print("Total rows after cleaning:", len(df))
