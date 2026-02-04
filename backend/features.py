import re

def extract_features(url):
    url = str(url)

    features = {}
    features["url_length"] = len(url)
    features["dot_count"] = url.count(".")
    features["digit_count"] = sum(char.isdigit() for char in url)
    features["has_at"] = 1 if "@" in url else 0
    features["has_hyphen"] = 1 if "-" in url else 0

    suspicious_words = ["login", "secure", "verify", "update", "account", "bank"]
    features["suspicious_word_count"] = sum(
        word in url.lower() for word in suspicious_words
    )

    return features
