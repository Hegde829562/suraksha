from flask import Flask, render_template, request, jsonify, send_from_directory
import json
import os
from datetime import datetime

app = Flask(__name__)

# --- Load lessons on startup ---
CONTENT_PATH = os.path.join(os.path.dirname(__file__), "content", "lesson.json")
with open(CONTENT_PATH, "r", encoding="utf-8") as f:
    LESSONS = json.load(f)

# In-memory “submissions” store (swap to DB later if needed)
SUBMISSIONS = []

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/learn")
def learn():
    persona = request.args.get("persona", "student")
    topics = LESSONS.get("topics", [])
    # Filter tips by persona (fallback to "all")
    for t in topics:
        t["tips_filtered"] = [tip for tip in t.get("tips", []) if persona in tip.get("audience", []) or "all" in tip.get("audience", [])]
    return render_template("learn.html", persona=persona, topics=topics)

@app.route("/simulate")
def simulate():
    return render_template("simulate.html")

@app.route("/quiz")
def quiz():
    persona = request.args.get("persona", "student")
    quiz_qs = LESSONS.get("quizzes", {}).get(persona, LESSONS.get("quizzes", {}).get("all", []))
    return render_template("quiz.html", persona=persona, questions=quiz_qs)

@app.route("/report")
def report():
    return render_template("report.html")

@app.route("/api/score", methods=["POST"])
def api_score():
    data = request.json or {}
    persona = data.get("persona", "student")
    score = int(data.get("score", 0))
    total = int(data.get("total", 0))
    SUBMISSIONS.append({
        "persona": persona,
        "score": score,
        "total": total,
        "ts": datetime.utcnow().isoformat() + "Z"
    })
    return jsonify({"ok": True})

@app.route("/api/tips", methods=["GET"])
def api_tips():
    # return general rapid-fire tips (for homepage carousel)
    tips = LESSONS.get("rapid_tips", [])
    return jsonify(tips)

@app.route("/api/report-scam", methods=["POST"])
def api_report_scam():
    """Collects non-sensitive incident info to generate next steps."""
    payload = request.json or {}
    # Minimal validation
    channel = payload.get("channel")  # e.g., UPI, SMS, WhatsApp, Call, Email
    loss = payload.get("loss")  # boolean or amount
    state = payload.get("state")  # for state cyber cell link hint
    SUBMISSIONS.append({"report": payload, "ts": datetime.utcnow().isoformat() + "Z"})
    # Return structured next steps (localized/India-specific but generic)
    steps = [
        "Immediately block/suspend the payment method (UPI app/netbanking debit card).",
        "Change your UPI PIN/email password and enable 2FA on all critical accounts.",
        "If money is debited, call your bank's 24x7 helpline and request to raise a fraud complaint.",
        "File a complaint at the national cybercrime portal: https://cybercrime.gov.in (dial 1930 for immediate financial fraud).",
        "Collect evidence: screenshots of messages, call logs, transaction IDs, the scammer’s handle/UPI ID.",
        "Do not delete messages or emails; they are evidence.",
    ]
    return jsonify({"ok": True, "recommended_steps": steps})

@app.errorhandler(404)
def not_found(e):
    return render_template("base.html", content="<div class='prose'><h2>404</h2><p>Page not found.</p></div>"), 404

if __name__ == "__main__":
    app.run(debug=True)
