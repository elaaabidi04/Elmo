# 🤖 Gemini Chatbot

> A persistent, session-aware AI chatbot powered by Google Gemini  
> Built with **Flask** · **SQLite** · **Google GenAI SDK**

---

## 📌 Overview

A full-stack AI chatbot web application that lets users have multi-turn conversations with Google's Gemini language model. Conversation history is retained across requests using SQLite, and a clean REST API can be consumed by any frontend.

| Detail | Value |
|--------|-------|
| Framework | Flask (Python) |
| AI Model | `gemini-2.0-flash` via Google GenAI SDK |
| Database | SQLite (`chat_memory.db`) |
| Cross-Origin | Flask-CORS enabled |
| Port | `5000` (localhost) |

---

## 📁 Project Structure

```
chatbot/
├── app.py              # Main Flask application
├── chat_memory.db      # SQLite database (auto-created)
└── templates/
    └── index.html      # Frontend chat UI
```

---

## ⚙️ Prerequisites

- Python 3.8+
- A valid Gemini API key → [aistudio.google.com](https://aistudio.google.com)
- `pip` package manager

---

## 🚀 Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/your-username/chatbot.git
cd chatbot
```

### 2. Install dependencies

```bash
pip install flask flask-cors google-genai
```

### 3. Set your Gemini API key

**Windows CMD:**
```cmd
set GEMINI_API_KEY=your_api_key_here
```

**PowerShell:**
```powershell
$env:GEMINI_API_KEY="your_api_key_here"
```

**macOS / Linux:**
```bash
export GEMINI_API_KEY=your_api_key_here
```

> ⚠️ Never hardcode your API key in source files. Always use environment variables.

### 4. Run the app

```bash
python app.py
```

Visit: [http://127.0.0.1:5000](http://127.0.0.1:5000)

---

## 🔌 API Reference

### `POST /chat`
Send a message and receive an AI reply.

**Request:**
```json
{ "message": "Hello!", "session_id": "user123" }
```

**Response:**
```json
{ "reply": "Hi there! How can I help?", "turns": 1 }
```

---

### `POST /clear`
Clear the conversation history for a session.

```json
{ "session_id": "user123" }
```

---

### `GET /history`
Retrieve full message history for a session.

```
GET /history?session_id=user123
```

```json
{ "messages": [...], "count": 10 }
```

---

## 🗄️ Database Schema

Auto-created on first run:

```sql
CREATE TABLE messages (
  id        INTEGER PRIMARY KEY AUTOINCREMENT,
  session   TEXT NOT NULL,
  role      TEXT NOT NULL,      -- 'user' or 'model'
  content   TEXT NOT NULL,
  timestamp TEXT NOT NULL
);
```

---

## 🛠️ Troubleshooting

| Error | Cause | Fix |
|-------|-------|-----|
| `Model not initialized` | Mixed old/new SDK usage | Use only `genai.Client()` — remove `genai.configure()` and `genai.GenerativeModel()` |
| `404 Model Not Found` | Wrong model name | Use `MODEL = "gemini-2.0-flash"` |
| `429 Rate Limit` | Free-tier quota exhausted | Generate a new API key or wait 24h for reset |

---

## 📝 Notes

- Each unique `session_id` maintains its own isolated conversation history.
- The SQLite database persists between server restarts as long as `chat_memory.db` is kept.
- For production, replace the Flask dev server with a WSGI server like **Gunicorn**.
- The app includes automatic retry logic on rate limit errors (3 attempts, 30s intervals).

---

## 📄 License

MIT

---

*Built with ❤️ using Flask + Google Gemini*
