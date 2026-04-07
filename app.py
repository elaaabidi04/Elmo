from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from google import genai
from google.genai import types
import sqlite3
import os
from datetime import datetime, UTC
import time

app = Flask(__name__)
CORS(app)

# --- CONFIG ---
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "AIzaSyAdmV8pSVzI_EClNItdDlcLzzS6ndrxbOg")
print(f"DEBUG: Using API Key starting with: {GEMINI_API_KEY[:8]}...")

# ✅ NEW SDK only — no genai.configure() or genai.GenerativeModel()
try:
    client = genai.Client(api_key=GEMINI_API_KEY)
    print("DEBUG: Gemini client initialized successfully.")
except Exception as e:
    print(f"CRITICAL ERROR: Failed to initialize Gemini client: {e}")
    client = None

MODEL = "gemini-2.0-flash"#gemini-1.5-flash-8b
DB_PATH = "chat_memory.db"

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
    return [
        types.Content(role=role, parts=[types.Part(text=content)])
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
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    if client is None:
        return jsonify({"error": "Gemini client not initialized."}), 500

    data = request.get_json()
    user_msg   = data.get("message", "").strip()
    session_id = data.get("session_id", "default")

    if not user_msg:
        return jsonify({"error": "Empty message"}), 400

    history = get_history(session_id)
    save_message(session_id, "user", user_msg)

    history.append(types.Content(role="user", parts=[types.Part(text=user_msg)]))

    # Retry up to 3 times on 429
    last_error = None
    for attempt in range(3):
        try:
            response = client.models.generate_content(model=MODEL, contents=history)
            reply = response.text
            break
        except Exception as e:
            last_error = e
            if "429" in str(e) or "RESOURCE_EXHAUSTED" in str(e):
                wait = 30 * (attempt + 1)  # 30s, 60s, 90s
                print(f"Rate limited. Waiting {wait}s before retry {attempt+1}/3...")
                time.sleep(wait)
            else:
                return jsonify({"error": str(e)}), 500
    else:
        return jsonify({"error": f"Rate limit exceeded after retries. Try again later. ({last_error})"}), 429

    save_message(session_id, "model", reply)
    turn_count = sum(1 for msg in get_history(session_id) if msg.role == "user")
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
        "messages": [{"role": m.role, "content": m.parts[0].text} for m in msgs],
        "count": len(msgs)
    })

if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)