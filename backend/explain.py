def explain_url(url, features):
    reasons = []

    if features["url_length"] > 75:
        reasons.append("URL length is unusually long")

    if features["digit_count"] > 5:
        reasons.append("URL contains many digits")

    if features["has_at"] == 1:
        reasons.append("URL contains '@' symbol")

    if features["suspicious_word_count"] > 0:
        reasons.append("Suspicious keywords found in URL")

    if features["has_hyphen"] == 1:
        reasons.append("URL contains hyphen (-)")

  
    if len(reasons) == 0:
        reasons.append("URL structure resembles legitimate websites")

    return reasons
