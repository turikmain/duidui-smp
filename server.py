
import os
import json
from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime

app = Flask(__name__)

CORS(app, origins=["https://turikmain.github.io"])

ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD")
DATA_FILE = "applications.json"

def load_apps():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_apps(apps):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(apps, f, ensure_ascii=False, indent=2)

@app.get("/")
def home():
    return "DUIDUI SMP Server is running!"

@app.post("/api/application")
def application():
    data = request.get_json(silent=True) or {}

    app_data = {
        "username": str(data.get("username", ""))[:32],
        "role": str(data.get("role", ""))[:40],
        "score": str(data.get("score", ""))[:10],
        "reason": str(data.get("reason", ""))[:1000],
        "experience": str(data.get("experience", ""))[:1000],
        "date": datetime.now().strftime("%d.%m.%Y %H:%M")
    }

    if not app_data["username"]:
        return jsonify({"ok": False}), 400

    apps = load_apps()
    apps.append(app_data)
    save_apps(apps)

    return jsonify({"ok": True})

@app.get("/api/applications")
def get_applications():
    if not ADMIN_PASSWORD:
        return jsonify({"error": "Server not configured"}), 500

    password = request.headers.get("X-Admin-Password", "")
    if password != ADMIN_PASSWORD:
        return jsonify({"error": "Access denied"}), 403

    return jsonify(load_apps())
