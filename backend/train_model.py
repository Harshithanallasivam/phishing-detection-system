import pandas as pd
import xgboost as xgb
import pickle
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

# -------------------------------
# Load dataset
# -------------------------------
data = pd.read_csv("final_dataset.csv")

# -------------------------------
# CLEAN DATA (CRITICAL)
# -------------------------------

# Drop URL column if present
if "url" in data.columns:
    data.drop(columns=["url"], inplace=True)

# Drop unnamed index columns
data = data.loc[:, ~data.columns.str.contains("^Unnamed")]

# Force numeric conversion
data = data.apply(pd.to_numeric, errors="coerce")

# Drop rows with NaN
data.dropna(inplace=True)

# -------------------------------
# Separate features & label
# -------------------------------
X = data.drop("label", axis=1)
y = data["label"]

# Convert to NumPy (IMPORTANT)
X = X.values
y = y.values

# -------------------------------
# Train-test split
# -------------------------------
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# -------------------------------
# Train XGBoost model
# -------------------------------
model = xgb.XGBClassifier(
    n_estimators=200,
    max_depth=6,
    learning_rate=0.1,
    subsample=0.8,
    colsample_bytree=0.8,
    eval_metric="logloss",
    random_state=42,
    tree_method="hist"
)

model.fit(X_train, y_train)

# -------------------------------
# Evaluate
# -------------------------------
y_pred = model.predict(X_test)
print("Accuracy:", accuracy_score(y_test, y_pred))

# -------------------------------
# Save model
# -------------------------------
with open("xgboost_model.pkl", "wb") as f:
    pickle.dump(model, f)

print("✅ Model saved as xgboost_model.pkl")

