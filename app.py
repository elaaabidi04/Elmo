from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import requests
import sqlite3
import os
from datetime import datetime, UTC

app = Flask(__name__)
CORS(app)

# --- CONFIG ---
NVIDIA_API_KEY = os.environ.get("NVIDIA_API_KEY", "select_your_api")
INVOKE_URL = "https://integrate.api.nvidia.com/v1/chat/completions"
MODEL = "meta/llama-4-maverick-17b-128e-instruct"
DB_PATH = "chat_memory.db"

print(f"DEBUG: Using NVIDIA API Key starting with: {NVIDIA_API_KEY[:10]}...")

# --- DATABASE SETUP ---
def init_db():
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            session   TEXT NOT NULL,
            role      TEXT NOT NULL,
            content   TEXT NOT NULL,
            timestamp TEXT NOT NULL
        )
    """)
    con.commit()
    con.close()

def get_history(session_id: str) -> list:
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    cur.execute(
        "SELECT role, content FROM messages WHERE session=? ORDER BY id ASC",
        (session_id,)
    )
    rows = cur.fetchall()
    con.close()
    # DB stores "model" but the API expects "assistant"
    return [
        {"role": "assistant" if role == "model" else role, "content": content}
        for role, content in rows
    ]

def save_message(session_id: str, role: str, content: str):
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    cur.execute(
        "INSERT INTO messages (session, role, content, timestamp) VALUES (?,?,?,?)",
        (session_id, role, content, datetime.now(UTC).isoformat())
    )
    con.commit()
    con.close()

def clear_session(session_id: str):
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    cur.execute("DELETE FROM messages WHERE session=?", (session_id,))
    con.commit()
    con.close()

# --- ROUTES ---
@app.route("/")
def index():
    return send_file("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    user_msg   = data.get("message", "").strip()
    session_id = data.get("session_id", "default")

    if not user_msg:
        return jsonify({"error": "Empty message"}), 400

    history = get_history(session_id)
    save_message(session_id, "user", user_msg)
    history.append({"role": "user", "content": user_msg})

    headers = {
        "Authorization": f"Bearer {NVIDIA_API_KEY}",
        "Accept": "application/json"
    }
    payload = {
        "model": MODEL,
        "messages": history,
        "max_tokens": 512,
        "temperature": 1.00,
        "top_p": 1.00,
        "frequency_penalty": 0.00,
        "presence_penalty": 0.00,
        "stream": False
    }

    try:
        resp = requests.post(INVOKE_URL, headers=headers, json=payload, timeout=30)
        resp.raise_for_status()
        reply = resp.json()["choices"][0]["message"]["content"]
    except requests.exceptions.HTTPError as e:
        status = e.response.status_code if e.response is not None else 500
        detail = e.response.text if e.response is not None else str(e)
        print(f"NVIDIA API error {status}: {detail}")
        return jsonify({"error": f"API error {status}: {detail}"}), status
    except Exception as e:
        print(f"Request failed: {e}")
        return jsonify({"error": str(e)}), 500

    save_message(session_id, "model", reply)
    turn_count = sum(1 for msg in get_history(session_id) if msg["role"] == "user")
    return jsonify({"reply": reply, "turns": turn_count})

@app.route("/clear", methods=["POST"])
def clear():
    session_id = request.get_json().get("session_id", "default")
    clear_session(session_id)
    return jsonify({"status": "cleared"})

@app.route("/history", methods=["GET"])
def history():
    session_id = request.args.get("session_id", "default")
    msgs = get_history(session_id)
    return jsonify({
        "messages": [{"role": m["role"], "content": m["content"]} for m in msgs],
        "count": len(msgs)
    })

if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)
