import pandas as pd
from features import extract_features

# Load cleaned dataset
df = pd.read_csv("final_dataset.csv")

feature_list = []

for url in df["url"]:
    feature_list.append(extract_features(url))

features_df = pd.DataFrame(feature_list)

# Combine features with label
final_features = pd.concat([features_df, df["label"]], axis=1)

# Save for model training
final_features.to_csv("features_dataset.csv", index=False)

print("Feature extraction completed")
print(final_features.head())
