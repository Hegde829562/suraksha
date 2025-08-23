from flask import Flask, render_template, request, jsonify, send_from_directory
import json
import os
from datetime import datetime
import random

app = Flask(__name__)

# --- Load lessons on startup ---
CONTENT_PATH = os.path.join(os.path.dirname(__file__), "content", "lesson.json")
with open(CONTENT_PATH, "r", encoding="utf-8") as f:
    LESSONS = json.load(f)

# In-memory submissions store
SUBMISSIONS = []

# Define some color themes to keep UI fresh
COLOR_THEMES = [
    {"bg": "#FFDEE9", "fg": "#333"},   # light pink
    {"bg": "#D4FC79", "fg": "#222"},   # greenish
    {"bg": "#C9FFBF", "fg": "#111"},   # mint
    {"bg": "#FBD786", "fg": "#000"},   # yellow-orange
    {"bg": "#A1C4FD", "fg": "#000"}    # blue gradient
]

def get_random_theme():
    """Pick a random theme for each request to make UI lively."""
    return random.choice(COLOR_THEMES)

@app.route("/")
def home():
    theme = get_random_theme()
    return render_template("index.html", title="Welcome to Suraksha", theme=theme)

@app.route("/learn")
def learn():
    persona = request.args.get("persona", "student")
    topics = LESSONS.get("topics", [])
    for t in topics:
        t["tips_filtered"] = [tip for tip in t.get("tips", [])
                              if persona in tip.get("audience", []) or "all" in tip.get("audience", [])]
    theme = get_random_theme()
    return render_template("learn.html", title="Learn with Suraksha", persona=persona, topics=topics, theme=theme)

@app.route("/simulate")
def simulate():
    theme = get_random_theme()
    return render_template("simulate.html", title="Simulate Scenarios", theme=theme)

@app.route("/quiz")
def quiz():
    persona = request.args.get("persona", "student")
    quiz_qs = LESSONS.get("quizzes", {}).get(persona, LESSONS.get("quizzes", {}).get("all", []))
    theme = get_random_theme()
    return render_template("quiz.html", title="Quiz Time!", persona=persona, questions=quiz_qs, theme=theme)

@app.route("/report")
def report():
    theme = get_random_theme()
    return render_template("report.html", title="Report an Incident", theme=theme)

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
    tips = LESSONS.get("rapid_tips", [])
    return jsonify(tips)

@app.route("/api/report-scam", methods=["POST"])
def api_report_scam():
    payload = request.json or {}
    SUBMISSIONS.append({"report": payload, "ts": datetime.utcnow().isoformat() + "Z"})
    steps = [
        "Immediately block/suspend the payment method (UPI app/netbanking debit card).",
        "Change your UPI PIN/email password and enable 2FA on all critical accounts.",
        "If money is debited, call your bank's 24x7 helpline and request to raise a fraud complaint.",
        "File a complaint at the national cybercrime portal: https://cybercrime.gov.in (dial 1930 for immediate financial fraud).",
        "Collect evidence: screenshots of messages, call logs, transaction IDs, the scammer’s handle/UPI ID.",
        "Do not delete messages or emails; they are evidence."
    ]
    return jsonify({"ok": True, "recommended_steps": steps})

@app.errorhandler(404)
def not_found(e):
    theme = get_random_theme()
    return render_template("base.html",
                           content="<div class='prose'><h2>404</h2><p>Page not found.</p></div>",
                           title="404 Not Found",
                           theme=theme), 404

if __name__== "__main__":
    app.run(debug=True)