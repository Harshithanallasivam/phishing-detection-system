import pickle
import numpy as np
from urllib.parse import urlparse

# ---------------------------------------------
# Load trained XGBoost model
# ---------------------------------------------
with open("xgboost_model.pkl", "rb") as f:
    model = pickle.load(f)

# ---------------------------------------------
# Feature extraction (same as training)
# ---------------------------------------------
def extract_features(url):
    return np.array([
        len(url),
        url.count("."),
        sum(c.isdigit() for c in url),
        1 if "@" in url else 0,
        1 if "-" in url else 0,
        sum(word in url.lower() for word in [
            "login", "secure", "verify", "update", "account", "bank"
        ])
    ]).reshape(1, -1)

# ---------------------------------------------
# URL detail extraction
# ---------------------------------------------
def extract_url_details(url):
    parsed = urlparse(url)
    domain = parsed.netloc

    return {
        "domain": domain,
        "uses_https": parsed.scheme == "https",
        "contains_hyphen": "-" in domain,
        "digit_count": sum(c.isdigit() for c in url),
        "suspicious_keywords": [
            w for w in ["login", "secure", "verify", "update", "account", "bank"]
            if w in url.lower()
        ]
    }

# ---------------------------------------------
# Explainability logic
# ---------------------------------------------
def explain(details):
    reasons = []
    risk = 0

    if details["contains_hyphen"]:
        reasons.append("Hyphenated domain detected")
        risk += 25

    if details["suspicious_keywords"]:
        reasons.append("Suspicious keywords found")
        risk += 30

    if not details["uses_https"]:
        reasons.append("No HTTPS encryption")
        risk += 15

    if details["digit_count"] > 3:
        reasons.append("Excessive digits in URL")
        risk += 10

    if risk >= 60:
        attack = "High-Risk Phishing"
    elif risk >= 30:
        attack = "Moderate-Risk Suspicious"
    else:
        attack = "Low-Risk / Legitimate"

    return risk, attack, reasons

# ---------------------------------------------
# MAIN
# ---------------------------------------------
if __name__ == "__main__":
    url = input("Enter URL to check: ").strip()

    if not url:
        print("No URL provided.")
        exit()

    features = extract_features(url)
    prediction = model.predict(features)[0]
    probability = float(model.predict_proba(features)[0][1]) * 100

    label = "PHISHING" if prediction == 1 else "LEGITIMATE"

    details = extract_url_details(url)
    risk, attack_type, reasons = explain(details)

    print("\n========== PhishNet URL Analysis ==========")
    print(f"URL           : {url}")
    print(f"Result        : {label}")
    print(f"Confidence    : {round(probability, 2)}%")
    print(f"Attack Type   : {attack_type}")
    print(f"Risk Score    : {risk}/100")

    print("\nReasons:")
    for r in reasons:
        print(f" - {r}")

    if label == "PHISHING":
        print("\n⚠️ Advisory: Do NOT enter passwords or OTPs on this website.")
    else:
        print("\n✅ Advisory: URL appears safe. Still verify website identity.")

    print("==========================================\n")
