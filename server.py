
import os
import requests
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)

CORS(app, origins=[
    "https://turikmain.github.io"
])

BOT_TOKEN = os.environ.get("BOT_TOKEN")
ADMIN_ID = os.environ.get("ADMIN_ID")

@app.get("/")
def home():
    return "DUIDUI SMP Staff Server is running!"

@app.post("/api/application")
def application():
    if not BOT_TOKEN or not ADMIN_ID:
        return jsonify({"error": "Server is not configured"}), 500

    data = request.get_json(silent=True) or {}

    username = str(data.get("username", ""))[:32]
    role = str(data.get("role", ""))[:40]
    score = str(data.get("score", ""))[:10]
    reason = str(data.get("reason", ""))[:1000]
    experience = str(data.get("experience", ""))[:1000]

    if not username or role not in ["Модератор", "Администратор"]:
        return jsonify({"error": "Invalid application"}), 400

    message = (
        "❄️ DUIDUI SMP — НОВАЯ ЗАЯВКА\n\n"
        f"👤 Ник: {username}\n"
        f"🛡 Должность: {role}\n"
        f"📊 Тест: {score}/25\n\n"
        f"📝 Причина:\n{reason}\n\n"
        f"⭐ Опыт:\n{experience}"
    )

    try:
        response = requests.post(
            f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
            json={
                "chat_id": ADMIN_ID,
                "text": message
            },
            timeout=15
        )
        response.raise_for_status()
        result = response.json()

        if not result.get("ok"):
            return jsonify({"error": "Telegram rejected message"}), 502

        return jsonify({"ok": True})

    except requests.RequestException:
        return jsonify({"error": "Could not send Telegram message"}), 502
