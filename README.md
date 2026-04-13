# ELMO — AI Chatbot with Memory

> A persistent, session-aware AI chatbot powered by Meta Llama 4 via NVIDIA NIM  
> Built with **Flask** · **SQLite** · **NVIDIA Inference API**

---

## Overview

A full-stack AI chatbot web application that lets users have multi-turn conversations with Meta's Llama 4 Maverick model. Conversation history is stored in SQLite and sent with every request so the model always has full context. A clean REST API is served by Flask and consumed by the included browser frontend (ELMO UI).

| Detail | Value |
|--------|-------|
| Framework | Flask (Python) |
| AI Model | `meta/llama-4-maverick-17b-128e-instruct` via NVIDIA NIM |
| Database | SQLite (`chat_memory.db`) |
| Cross-Origin | Flask-CORS enabled |
| Port | `5000` (localhost) |

---

## Project Structure

```
chatbot/
├── app.py              # Flask application + API routes
├── index.html          # Frontend chat UI (ELMO)
├── chat_memory.db      # SQLite database (auto-created on first run)
└── requirements.txt    # Python dependencies
```

---

## Prerequisites

- Python 3.8+
- A valid NVIDIA API key → [build.nvidia.com](https://build.nvidia.com)
- `pip` package manager

---

## Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/your-username/chatbot.git
cd chatbot
```

### 2. Install dependencies

```bash
pip install flask flask-cors requests
```

### 3. Set your NVIDIA API key

**Windows CMD:**
```cmd
set NVIDIA_API_KEY=nvapi-your_key_here
```

**PowerShell:**
```powershell
$env:NVIDIA_API_KEY="nvapi-your_key_here"
```

**macOS / Linux:**
```bash
export NVIDIA_API_KEY=nvapi-your_key_here
```

> Never hardcode your API key in source files. Always use environment variables.

### 4. Run the app

```bash
python app.py
```

Visit: [http://127.0.0.1:5000](http://127.0.0.1:5000)

---

## API Reference

### `POST /chat`
Send a message and receive an AI reply. Full session history is included automatically.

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

**Request:**
```json
{ "session_id": "user123" }
```

---

### `GET /history`
Retrieve full message history for a session.

```
GET /history?session_id=user123
```

**Response:**
```json
{ "messages": [{"role": "user", "content": "..."}, ...], "count": 10 }
```

---

## Database Schema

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

Roles are stored as `user` / `model` internally and mapped to `user` / `assistant` when sent to the NVIDIA API.

---

## Troubleshooting

| Error | Cause | Fix |
|-------|-------|-----|
| `401 Unauthorized` | Invalid or missing API key | Set `NVIDIA_API_KEY` env var to a valid key from [build.nvidia.com](https://build.nvidia.com) |
| `429 Rate Limited` | Free-tier quota exhausted | Wait and retry — free tier resets periodically |
| `Failed to fetch` | Flask server not running | Run `python app.py` and open `http://127.0.0.1:5000` — do not open `index.html` directly |
| `500 API error` | Bad payload or model unavailable | Check model name and NVIDIA service status |

---

## Notes

- Each unique `session_id` maintains its own isolated conversation history.
- `chat_memory.db` persists between server restarts — delete it to start fresh.
- For production, replace the Flask dev server with a WSGI server like **Gunicorn**.
- The frontend generates a random `session_id` per browser tab, so multiple tabs run independent conversations.

---

## License

MIT

---

*Built with Flask + Meta Llama 4 via NVIDIA NIM*
