import pandas as pd
import lightgbm as lgb
import pickle

df = pd.read_csv("merged_dataset_balanced.csv")

X = df.drop("label", axis=1)
y = df["label"]

model = lgb.LGBMClassifier(
    n_estimators=300,
    learning_rate=0.05,
    num_leaves=32
)

model.fit(X, y)

with open("lightgbm_model.pkl", "wb") as f:
    pickle.dump(model, f)

print("LightGBM model saved successfully")