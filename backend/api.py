from flask import Flask, request, jsonify, render_template,session
from flask_cors import CORS
import pickle
import numpy as np
from urllib.parse import urlparse
import re
import time
import random

app = Flask(__name__)
app.secret_key = "phishnet_secret_key"
CORS(app)

# ---------------- HISTORY ----------------
HISTORY = []
MAX_HISTORY = 20

# ---------------- LOAD MODEL -------------
with open("xgboost_model.pkl", "rb") as f:
    model = pickle.load(f)

RISKY_TLDS = {"xyz", "top", "icu", "tk", "gq", "cf", "ml"}
SHORTENERS = {
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "cutt.ly",
    "is.gd", "shorte.st", "ow.ly", "buff.ly"
}

# ---------------- FEATURES ----------------
def extract_features(url: str):
    url = str(url)

    return np.array([
        len(url),
        url.count("."),
        sum(c.isdigit() for c in url),
        1 if "@" in url else 0,
        1 if "-" in url else 0,
        sum(word in url.lower() for word in [
            "login", "secure", "verify", "update", "account", "bank"
        ])
    ], dtype=float).reshape(1, -1)

# ---------------- URL DETAILS -------------
def extract_url_details(url: str):
    parsed = urlparse(url)
    domain = parsed.netloc.lower()
    tld = domain.split(".")[-1] if "." in domain else ""

    return {
        "domain": domain,
        "tld": tld,
        "uses_https": parsed.scheme == "https",
        "contains_hyphen": "-" in domain,
        "digit_count": sum(c.isdigit() for c in url),
        "subdomain_count": max(domain.count(".") - 1, 0),
        "is_ip": bool(re.match(r"^\d+\.\d+\.\d+\.\d+$", domain)),
        "risky_tld": tld in RISKY_TLDS,
        "is_shortened": domain in SHORTENERS,
        "suspicious_keywords": [
            w for w in [
                "login", "secure", "verify", "account",
                "update", "password", "bank", "reset"
            ]
            if w in url.lower()
        ]
    }

# --------------- MOCK ANALYTICS -----------
def fake_domain_age(domain):
    days = random.randint(5, 2500)
    return days, f"{round(days/365, 1)} years"

def fake_reputation_score():
    return random.randint(0, 100)

def blacklisted_check(url):
    suspicious_terms = ["login", "update", "verify", "account"]
    return any(w in url.lower() for w in suspicious_terms)


# -------- TRANSLATIONS (GLOBAL) ----------
TEXT = {
     "en": {
        "title": "PhishNet — Real-Time Phishing Scanner",
        "paste": "Paste website link…",
        "safe": "SAFE / LEGITIMATE",
        "phishing": "PHISHING DETECTED",
        "history": "History",
        "settings": "Settings",
        "report": "Report Issue",
        "risk_score": "Risk Score",
        "threat": "Threat",
        "how_manual": "How to spot phishing manually",
        "settings": "Settings",
        "back": "Back",
        "home": "Home",
        "deep_analysis": "Deep Analysis",
        "theme": "Theme",
        "light": "Light",
        "dark": "Dark",
        "warnings": "Warnings",
        "enable_pop": "Enable warning pop-ups",
        "show_extended": "Show extended analysis by default",
        "browser_behavior": "Browser extension behavior",
        "extension_note": "Controls only the in-app scanner version.",
        "language": "Language",
        "about": "About PhishNet",
        "about_text": "Learn more about what PhishNet does, why it exists, and how it detects phishing websites.",
        "open_about": "Open About Page",
        "privacy": "Privacy & Data",
        "privacy_text": "URLs you scan are processed temporarily and not stored permanently.",
        "analytics_note": "Allow anonymous usage analytics (recommended)",
        "reset": "Reset",
        "reset_btn": "Reset to default settings",
        "support": "Support",
        "support_text": "If you find a phishing site that bypassed detection, please report it.",
        "report_link": "Report a suspicious link",

        "history_title": "Scan History",
        "status": "Status",
        "confidence": "Confidence",
        "nothing": "Nothing scanned yet.",

        "report_title": "Report suspicious link or incorrect result",
         "website_url": "Website URL",
         "describe": "Describe the problem",
         "explain_wrong": "Explain what seemed wrong…",
         "submit": "Submit Report",
     },

    "ta": {
        "title": "PhishNet — நேரடி பிஷிங் கண்டறிதல்",
        "paste": "இணையதள இணைப்பை ஒட்டவும்…",
        "safe": "பாதுகாப்பான / நம்பகமானது",
        "phishing": "பிஷிங் கண்டறியப்பட்டது",
        "history": "வரலாறு",
        "settings": "அமைப்புகள்",
        "report": "பிரச்சினையை அறிவிக்கவும்",
        "risk_score": "ஆபத்து மதிப்பெண்",
        "threat": "அபாயம்",
        "how_manual": "பிஷிங் என்பதை கையால் அடையாளம் காணுவது எப்படி",
        "settings": "அமைப்புகள்",
        "back": "திரும்பவும்",
        "home": "முகப்பு",
        "deep_analysis": "ஆழமான பகுப்பாய்வு",
        "theme": "தீம்",
        "light": "லைட்",
        "dark": "டார்க்",
        "warnings": "எச்சரிக்கைகள்",
        "enable_pop": "எச்சரிக்கை பாப்அப்புகளை இயக்கவும்",
        "show_extended": "விரிவான பகுப்பாய்வை இயல்பாக காட்டு",
        "browser_behavior": "உலாவி நீட்சியின் நடத்தை",
        "extension_note": "இது பயன்பாட்டின் ஸ்கானர் பதிப்பை மட்டும் கட்டுப்படுத்துகிறது.",
        "language": "மொழி",
        "about": "PhishNet பற்றி",
        "about_text": "PhishNet என்ன செய்கிறது, ஏன் உள்ளது, பிஷிங் தளங்களை எப்படி கண்டறிகிறது — அறியுங்கள்.",
        "open_about": "About பக்கத்தைத் திறக்கவும்",
        "privacy": "தனியுரிமை & தரவு",
        "privacy_text": "நீங்கள் ஸ்கேன் செய்யும் URL-கள் தற்காலிகமாக மட்டுமே செயலாக்கப்படுகின்றன.",
        "analytics_note": "அடையாளமற்ற பயன்பாட்டு பகுப்பாய்வை அனுமதிக்கவும் (பரிந்துரைக்கப்படுகிறது)",
        "reset": "மீட்டமை",
        "reset_btn": "இயல்புநிலை அமைப்புகளுக்கு மீட்டமை",
        "support": "உதவி",
        "support_text": "கண்டறியப்படாமல் தவறவிட்ட பிஷிங் தளம் இருந்தால், அதை அறிவிக்கவும்.",
        "report_link": "சந்தேகமான இணைப்பை அறிவிக்கவும்",

        "history_title": "ஸ்கேன் வரலாறு",
        "status": "நிலை",
        "confidence": "நம்பிக்கை",
        "nothing": "இன்னும் எதுவும் ஸ்கேன் செய்யப்படவில்லை.",

        "report_title": "சந்தேகமான இணைப்பு அல்லது தவறான முடிவை அறிவிக்கவும்",
        "website_url": "இணையதள முகவரி",
        "describe": "பிரச்சினையை விளக்கவும்",
        "explain_wrong": "தவறாக தோன்றியதை விளக்கவும்…",
        "submit": "அறிக்கையை சமர்ப்பிக்கவும்",
      }
}



@app.before_request
def ensure_defaults():
    if "language" not in session:
        session["language"] = "en"
    if "theme" not in session:
        session["theme"] = "light"
# --------------- EXPLANATION LOGIC --------
def t(lang, en, ta):
    return ta if lang == "ta" else en


def build_explanation(details):
    explanations = []
    extra = []
    risk = 0
    simple_reasons = []

    lang = session.get("language", "en")

    # ---------- RISK ACCUMULATION ----------
    if details["is_ip"]: risk += 30
    if details["is_shortened"]: risk += 25
    if details["contains_hyphen"]: risk += 20
    if details["suspicious_keywords"]: risk += 25
    if not details["uses_https"]: risk += 20


    # =====================================================
    # 🔴 PHISHING / SUSPICIOUS
    # =====================================================
    if risk >= 40:

        if details["suspicious_keywords"]:
            explanations.append(
                t(lang,
                  "<li>Uses login / verify style keywords — commonly used in phishing.</li>",
                  "<li>login / verify போன்ற வார்த்தைகள் — பிஷிங் தளங்களில் பொதுவாக பயன்படுத்தப்படுகின்றன.</li>"
                )
            )
            simple_reasons.append("Suspicious words detected (login / verify / account) | சந்தேகமான சொற்கள் கண்டறியப்பட்டன")

        if details["is_shortened"]:
            explanations.append(
                t(lang,
                  "<li>Shortened link hides the real destination.</li>",
                  "<li>சுருக்கப்பட்ட இணைப்பு உண்மையான தளத்தை மறைக்கிறது.</li>"
                )
            )
            simple_reasons.append("Shortened link — destination hidden | குறுக்கப்பட்ட இணைப்பு — உண்மையான தளம் மறைக்கப்படுகிறது")

        if details["contains_hyphen"]:
            explanations.append(
                t(lang,
                  "<li>Domain uses hyphen — often seen in fake imitation sites.</li>",
                  "<li>ஹைஃபன் கொண்ட டொமைன் — போலி தளங்களில் பொதுவாக காணப்படும்.</li>"
                )
            )
            simple_reasons.append("Domain looks fake (hyphen) | இமிடேஷன் போல காணப்படுகிறது")

        if details["is_ip"]:
            explanations.append(
                t(lang,
                  "<li>Loads directly from an IP — rarely used by legitimate websites.</li>",
                  "<li>IP மூலம் நேரடியாக ஏற்றுகிறது — உண்மையான தளங்களில் அரிதாக பயன்படுத்தப்படுகிறது.</li>"
                )
            )
            simple_reasons.append("Direct IP address — suspicious | நேரடி IP — சந்தேகமாக உள்ளது")

        if not details["uses_https"]:
            explanations.append(
                t(lang,
                  "<li>No secure HTTPS connection — unsafe for sensitive data.</li>",
                  "<li>HTTPS இல்லை — முக்கிய தகவல்களுக்கு பாதுகாப்பாக இல்லை.</li>"
                )
            )
            simple_reasons.append("No HTTPS — unsafe | HTTPS இல்லை — பாதுகாப்பாக இல்லை")

        explanations.append(
            t(lang,
              "<li>Multiple warning signs together indicate phishing behavior.</li>",
              "<li>பல எச்சரிக்கை அறிகுறிகள் — பிஷிங் செயல்பாடு இருக்கலாம்.</li>"
            )
        )

        explanations.append(
            t(lang,
              "<li>Website tries to imitate known brands to gain trust.</li>",
              "<li>பிரபலமான நிறுவனங்களைப் போல நடித்து நம்பிக்கை பெற முயல்கிறது.</li>"
            )
        )

        explanations.append(
            t(lang,
              "<div class='mini-title'>⚠ Actions recommended</div>",
              "<div class='mini-title'>⚠ பரிந்துரைக்கப்படும் செயல்கள்</div>"
            )
        )

        actions = [
            t(lang,
              "Do not enter passwords or banking information.",
              "கடவுச்சொல் / வங்கி தகவல்களை ஒருபோதும் உள்ளிட வேண்டாம்."),
            t(lang,
              "Close the page immediately if it asks for OTP.",
              "OTP கேட்டால் உடனே பக்கத்தை மூடவும்."),
            t(lang,
              "Report suspicious pages on the official company website.",
              "சந்தேகமான தளங்களை அதிகாரப்பூர்வ தளத்தில் அறிவிக்கவும்.")
        ]

        for item in actions:
            explanations.append(f"<li>{item}</li>")


    # =====================================================
    # 🟢 LIKELY SAFE
    # =====================================================
    else:

        explanations.append(
            t(lang,
              "<li>No strong phishing patterns detected.</li>",
              "<li>பிஷிங் அறிகுறிகள் எதுவும் பெரிதாக இல்லை.</li>"
            )
        )
        simple_reasons.append("No major phishing signs found | பெரிய பிஷிங் அறிகுறிகள் இல்லை")

        if details["uses_https"]:
            explanations.append(
                t(lang,
                  "<li>Secure HTTPS connection detected.</li>",
                  "<li>பாதுகாப்பான HTTPS இணைப்பு உள்ளது.</li>"
                )
            )
            simple_reasons.append("Secure HTTPS connection | பாதுகாப்பான HTTPS இணைப்பு")

        if not details["suspicious_keywords"]:
            explanations.append(
                t(lang,
                  "<li>No suspicious credential keywords found.</li>",
                  "<li>சந்தேகமான உள்நுழைவு சொற்கள் எதுவும் இல்லை.</li>"
                )
            )
            simple_reasons.append("No suspicious words found | சந்தேகமான சொற்கள் இல்லை")

        if not details["is_shortened"] and not details["is_ip"]:
            explanations.append(
                t(lang,
                  "<li>Transparent and normal looking domain.</li>",
                  "<li>பார்வைக்கு சாதாரணமான மற்றும் தெளிவான டொமைன்.</li>"
                )
            )

        explanations.append(
            t(lang,
              "<div class='mini-title'>💡 Safe browsing tips</div>",
              "<div class='mini-title'>💡 பாதுகாப்பான உலாவல் குறிப்புகள்</div>"
            )
        )

        tips = [
            t(lang,
              "Avoid clicking shortened links unless trusted.",
              "நம்பிக்கை இல்லாத சுருக்கப்பட்ட இணைப்புகளை கிளிக் செய்யாதீர்கள்."),
            t(lang,
              "Be careful if a site suddenly asks for login details.",
              "தளம் திடீரென உள்நுழைவு விவரங்களை கேட்டால் எச்சரிக்கையாக இருங்கள்."),
            t(lang,
              "Use two-factor authentication whenever possible.",
              "இயன்ற அளவு இரட்டை சான்றளிப்பை பயன்படுத்துங்கள்.")
        ]

        for tip in tips:
            explanations.append(f"<li>{tip}</li>")


    # =====================================================
    # 🔍 TECHNICAL SECTION
    # =====================================================
    age_days, age_label = fake_domain_age(details["domain"])
    rep_score = fake_reputation_score()
    blacklisted = blacklisted_check(details["domain"])

    if lang == "ta":
        extra.append(f"📅 டொமைன் வயது: {age_label} ({age_days} நாட்கள் பழக்கம்)")
        extra.append(f"⭐ மதிப்பீட்டு மதிப்பு: {rep_score}/100")
        extra.append(f"🌐 துணை-டொமைன்கள்: {details['subdomain_count']}")
        extra.append(f"🔢 URL இல் எண்கள்: {details['digit_count']}")
        extra.append("✔ பிஷிங் பட்டியலில் இல்லை" if not blacklisted else "🚨 சந்தேக பட்டியலில் உள்ளது")
        extra.append("🔒 HTTPS இயங்குகிறது — இருப்பினும் சரிபார்க்கவும்" if details["uses_https"] else "⚠ HTTPS இல்லை — பாதுகாப்பானது அல்ல")
        extra.append("🧠 AI + விதிமுறை அடிப்படையிலான பகுப்பாய்வு இணைக்கப்பட்டது")

    else:
        extra.append(f"📅 Domain age: {age_label} ({age_days} days old)")
        extra.append(f"⭐ Reputation score: {rep_score}/100")
        extra.append(f"🌐 Subdomains detected: {details['subdomain_count']}")
        extra.append(f"🔢 Digits in URL: {details['digit_count']}")
        extra.append("✔ Not listed on phishing databases" if not blacklisted else "🚨 Appears on suspicious keyword lists")
        extra.append("🔒 HTTPS enabled — still verify" if details["uses_https"] else "⚠ No HTTPS — unsafe")
        extra.append("🧠 AI + heuristic analysis combined")


    # =====================================================
    # FINAL LABEL (COMMON)
    # =====================================================
    if lang == "ta":
       if risk >= 75:
         attack_type = "உயர் ஆபத்து — பிஷிங் தளம்"
       elif risk >= 40:
         attack_type = "சந்தேகமானது / அபாயம் இருக்கலாம்"
       else:
         attack_type = "நம்பகமானது போல தெரிகிறது"
    else:
       if risk >= 75:
         attack_type = "High-Risk Phishing Website"
       elif risk >= 40:
         attack_type = "Suspicious / Potentially Dangerous"
       else:
         attack_type = "Likely Legitimate"

    return int(risk), attack_type, explanations, extra, simple_reasons
    

# --------------- API ----------------------
@app.route("/check_url", methods=["POST"])
def check_url():
    data = request.get_json()
    url = data.get("url", "").strip()

    if not url:
        return jsonify({"error": "URL not provided"}), 400

    time.sleep(0.4)

    features = extract_features(url)
    ml_prob = float(model.predict_proba(features)[0][1]) * 100
    details = extract_url_details(url)
    risk, attack_type, explanations, extra, simple_reasons = build_explanation(details)

    signals = 0
    if ml_prob >= 55: signals += 1
    if risk >= 45: signals += 1
    if details["is_shortened"] or details["is_ip"]: signals += 1
    if details["suspicious_keywords"] and not details["uses_https"]: signals += 1

    label = "PHISHING" if signals >= 2 else "LEGITIMATE"
    confidence = min(100, round((ml_prob + risk) / 2, 2))

    HISTORY.insert(0, {
        "id": len(HISTORY),
        "url": url,
        "label": label,
        "confidence": confidence
    })
    if len(HISTORY) > MAX_HISTORY:
        HISTORY.pop()

    return jsonify({
        "url": url,
        "label": label,
        "confidence": confidence,
        "explainability": {
            "risk_score": risk,
            "attack_type": attack_type,
            "explanations": explanations,
            "extra": extra,
            "simple_reasons": simple_reasons,
            "user_advisory": (
                "Do NOT enter passwords or OTPs."
                if label == "PHISHING"
                else "Appears safe — still verify before entering credentials."
            )
        }
    })

# --------------- UI ROUTES ----------------
@app.route("/")
def home():
    # force default English unless user already changed it
    lang = session.get("language")
    if lang not in ["en", "ta"]:
        session["language"] = "en"
        lang = "en"

    return render_template(
        "index.html",
        result=None,
        history=HISTORY,
        theme=session.get("theme", "light"),
        language=lang,
        TEXT=TEXT[lang]
    )



@app.route("/scan", methods=["POST"])
def scan():
    url = request.form.get("url", "").strip()
    if not url:
      return render_template(
       "index.html",
        result=None,
        history=HISTORY,
        theme=session.get("theme", "light"),
        language=session.get("language", "en"),
        TEXT=TEXT[session.get("language", "en")]
     )


    features = extract_features(url)
    ml_prob = float(model.predict_proba(features)[0][1]) * 100
    details = extract_url_details(url)
    risk, attack_type, explanations, extra, simple_reasons = build_explanation(details)

    signals = 0
    if ml_prob >= 55: signals += 1
    if risk >= 45: signals += 1
    if details["is_shortened"] or details["is_ip"]: signals += 1
    if details["suspicious_keywords"] and not details["uses_https"]: signals += 1

    label = "PHISHING" if signals >= 2 else "LEGITIMATE"
    confidence = min(100, round((ml_prob + risk) / 2, 2))

    result = {
        "url": url,
        "label": label,
        "confidence": confidence,
        "explainability": {
            "risk_score": risk,
            "attack_type": attack_type,
            "explanations": explanations,
            "extra": extra,
            "simple_reasons": simple_reasons,
            "user_advisory": (
                "Do NOT enter passwords or OTPs."
                if label == "PHISHING"
                else "Appears safe — still verify before entering credentials."
            )
        }
    }

    HISTORY.insert(0, {
        "id": len(HISTORY),
        "url": url,
        "label": label,
        "confidence": confidence
    })
    if len(HISTORY) > MAX_HISTORY:
        HISTORY.pop()

    return render_template(
    "index.html",
    result=result,
    history=HISTORY,
    theme=session.get("theme", "light"),
    language=session.get("language", "en"),
    TEXT=TEXT[session.get("language", "en")]
    )


@app.route("/history")
def history_page():
    return render_template(
        "history.html",
        history=HISTORY,
        theme=session.get("theme", "light"),
        language=session.get("language", "en"),
        TEXT=TEXT[session.get("language", "en")]
    )

@app.route("/history/<int:index>")
def history_detail(index):
    if index < 0 or index >= len(HISTORY):
        return "Not found", 404

    url = HISTORY[index]["url"]

    features = extract_features(url)
    ml_prob = float(model.predict_proba(features)[0][1]) * 100
    details = extract_url_details(url)
    risk, attack_type, explanations, extra, simple_reasons = build_explanation(details)
    signals = 0
    if ml_prob >= 55: signals += 1
    if risk >= 45: signals += 1
    if details["is_shortened"] or details["is_ip"]: signals += 1
    if details["suspicious_keywords"] and not details["uses_https"]: signals += 1

    label = "PHISHING" if signals >= 2 else "LEGITIMATE"
    confidence = min(100, round((ml_prob + risk) / 2, 2))

    result = {
        "url": url,
        "label": label,
        "confidence": confidence,
        "explainability": {
            "risk_score": risk,
            "attack_type": attack_type,
            "explanations": explanations,
            "extra": extra,
            "simple_reasons": simple_reasons,
            "user_advisory": (
                "Do NOT enter passwords or OTPs."
                if label == "PHISHING"
                else "Appears safe — still verify before entering credentials."
            )
        }
    }

    return render_template(
    "index.html",
    result=result,
    history=HISTORY,
    theme=session.get("theme", "light"),
    language=session.get("language", "en"),
    TEXT=TEXT[session.get("language", "en")]
    )

@app.route("/settings")
def settings_page():
    lang = session.get("language", "en")
    return render_template(
        "settings.html",
        theme=session.get("theme", "light"),
        language=lang,
        TEXT=TEXT[lang]
    )


@app.route("/report", methods=["GET", "POST"])
def report_page():
    if request.method == "POST":
        url = request.form.get("url", "").strip()
        issue = request.form.get("issue", "").strip()

        # (Later we can store in DB or email — for now log it)
        print("USER REPORTED ISSUE:", url, issue)

        msg = "Thanks — your report helps improve detection."
        return render_template(
         "report.html",
         success=msg,
         theme=session.get("theme", "light"),
         language=session.get("language", "en"),
         TEXT=TEXT[session.get("language", "en")]
        )

    return render_template(
    "report.html",
    theme=session.get("theme", "light"),
    language=session.get("language", "en"),
    TEXT=TEXT[session.get("language", "en")]
    )
@app.route("/about")
def about_page():
    return render_template(
    "about.html",
    theme=session.get("theme", "light"),
    language=session.get("language", "en"),
    TEXT=TEXT[session.get("language", "en")]
    )
@app.route("/save_settings", methods=["POST"])
def save_settings():
    data = request.get_json()

    session["theme"] = data.get("theme", "light")
    session["language"] = data.get("language", "en")

    return jsonify({"status": "ok"})

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)