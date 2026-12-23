import json
from pathlib import Path
from flask import Flask, jsonify, request, render_template

from assistant.personal_qa import PersonalAI

BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR / "frontend"
DATA_FILE = BASE_DIR / "personal_data.json"

app = Flask(__name__, static_folder=str(FRONTEND_DIR), static_url_path="/static",
            template_folder=str(FRONTEND_DIR))
app.config["JSON_AS_ASCII"] = False
ai = PersonalAI(DATA_FILE)

@app.get("/")
def home():
    return render_template("index.html")

@app.get("/api/health")
def health():
    return jsonify({"status": "ok", "assistant": "ANUPRIYA AI",
                    "mode": "personal-data retrieval; no pretrained model"})

@app.get("/api/profile")
def profile():
    try:
        data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        safe = dict(data)
        safe_profile = dict(data.get("personal_profile", {}))
        safe_profile.pop("phone", None)
        safe_profile.pop("email", None)
        safe["personal_profile"] = safe_profile
        return jsonify(safe)
    except (OSError, json.JSONDecodeError):
        app.logger.exception("Profile load failed")
        return jsonify({"error": "Profile data could not be loaded."}), 500

@app.post("/api/ask")
def ask():
    payload = request.get_json(silent=True) or {}
    question = payload.get("question")
    if not isinstance(question, str) or not question.strip():
        return jsonify({"answer": "Please enter a question."}), 400
    if len(question) > 1000:
        return jsonify({"answer": "Please keep your question under 1000 characters."}), 400
    try:
        return jsonify({"answer": ai.ask(question.strip())})
    except Exception:
        app.logger.exception("Question answering failed")
        return jsonify({"answer": "Sorry, something went wrong. Check the server terminal."}), 500

if __name__ == "__main__":
    print("ANUPRIYA AI running at http://127.0.0.1:5000")
    app.run(host="127.0.0.1", port=5000, debug=False)
