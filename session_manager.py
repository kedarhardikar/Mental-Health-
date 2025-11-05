import os
import json
import uuid

SESSION_PATH = "sessions"

if not os.path.exists(SESSION_PATH):
    os.makedirs(SESSION_PATH)

def list_sessions():
    sessions = []
    for f in os.listdir(SESSION_PATH):
        if f.endswith(".json"):
            sid = f.replace(".json", "")
            with open(os.path.join(SESSION_PATH, f), "r") as file:
                try:
                    hist = json.load(file)
                    title = hist[0]['text'] if hist and hist[0]["sender"] == "System" else f"Chat {sid[:6]}"
                except Exception:
                    title = f"Chat {sid[:6]}"
            sessions.append((sid, title))
    return sessions

def load_session(session_id):
    with open(os.path.join(SESSION_PATH, f"{session_id}.json"), "r") as f:
        return json.load(f)

def create_session(name="Untitled"):
    session_id = str(uuid.uuid4())
    chat_history = [
        {"sender": "System", "text": name},
        {
            "sender": "Bot",
            "text": "Hi, I'm your mental health support chatbot. I'm here to help answer any questions you have, listen, and support you without judgment. How can I help you today?"
        }
    ]
    save_session(session_id, chat_history)
    return session_id, chat_history

def save_session(session_id, chat_history):
    with open(os.path.join(SESSION_PATH, f"{session_id}.json"), "w") as f:
        json.dump(chat_history, f)

def rename_session(session_id, new_title):
    path = os.path.join(SESSION_PATH, f"{session_id}.json")
    if not os.path.exists(path):
        return
    with open(path, "r+") as f:
        hist = json.load(f)
        if hist and hist[0]["sender"] == "System":
            hist[0]["text"] = new_title
        f.seek(0)
        f.truncate()
        json.dump(hist, f)
