import os
import json
import uuid

SESSION_PATH = "sessions"

if not os.path.exists(SESSION_PATH):
    os.makedirs(SESSION_PATH)

def list_sessions():
    # Return tuples of (id, display_title)
    sessions = []
    for f in os.listdir(SESSION_PATH):
        if f.endswith(".json"):
            sid = f.replace(".json", "")
            with open(os.path.join(SESSION_PATH, f), "r") as file:
                try:
                    hist = json.load(file)
                    title = hist[0]['text'][:40] if hist else f"Chat {sid[:6]}"
                except Exception:
                    title = f"Chat {sid[:6]}"
            sessions.append((sid, title))
    return sessions

def load_session(session_id):
    with open(os.path.join(SESSION_PATH, f"{session_id}.json"), "r") as f:
        return json.load(f)

def create_session(name="Untitled Chat"):
    session_id = str(uuid.uuid4())
    chat_history = [{"sender":"System","text":name}]
    save_session(session_id, chat_history)
    return session_id, chat_history

def save_session(session_id, chat_history):
    with open(os.path.join(SESSION_PATH, f"{session_id}.json"), "w") as f:
        json.dump(chat_history, f)

def rename_session(session_id, new_title):
    path = os.path.join(SESSION_PATH, f"{session_id}.json")
    if not os.path.exists(path):
        return
    with open(path,"r+") as f:
        hist = json.load(f)
        if hist:
            hist[0]["text"] = new_title
        f.seek(0)
        f.truncate(0)
        json.dump(hist, f)
