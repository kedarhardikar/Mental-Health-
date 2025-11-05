import streamlit as st
from session_manager import list_sessions, load_session, create_session, save_session, rename_session
from chatui import display_chat
from response_pipeline import get_chatbot_response, get_overall_sentiment, llm
import os

st.set_page_config(page_title="Mental Health Support Chatbot", layout="wide")

def load_session_by_id(session_id):
    st.session_state.session_id = session_id
    st.session_state.chat_history = load_session(session_id)
    if st.session_state.chat_history and st.session_state.chat_history[0]["sender"] == "System":
        st.session_state.session_name = st.session_state.chat_history[0]["text"]
    else:
        st.session_state.session_name = "Untitled"

def delete_session_by_id(session_id):
    path = os.path.join("sessions", f"{session_id}.json")
    if os.path.exists(path):
        os.remove(path)
    if st.session_state.get("session_id") == session_id:
        st.session_state.session_id = None
        st.session_state.chat_history = []
        st.session_state.session_name = None

def set_session_name(session_id, name):
    rename_session(session_id, name)

if "session_id" not in st.session_state:
    st.session_state.session_id = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "user_input" not in st.session_state:
    st.session_state.user_input = ""
if "session_name" not in st.session_state:
    st.session_state.session_name = None
if "new_chat_name" not in st.session_state:
    st.session_state.new_chat_name = ""

st.sidebar.markdown("<h2>🗂️ Your Chats</h2>", unsafe_allow_html=True)
sessions = list_sessions()
for sid, name in sessions:
    selected = sid == st.session_state.session_id
    show_name = name if name and name not in ("None", "") else "Untitled"
    cols = st.sidebar.columns([8, 2])
    with cols[0]:
        if st.button(show_name, key=f"open_{sid}"):
            load_session_by_id(sid)
    with cols[1]:
        if st.button("🗑️", key=f"del_{sid}"):
            delete_session_by_id(sid)

def start_new_chat():
    title = st.session_state.new_chat_name.strip()
    if title:
        session_id, chat_history = create_session(name=title)
        st.session_state.session_id = session_id
        st.session_state.chat_history = chat_history
        st.session_state.session_name = title
        st.session_state.user_input = ""
        st.session_state.new_chat_name = ""  # reset input box

with st.sidebar.expander("Start a New Conversation", expanded=True):
    st.text_input(
        "Topic or feeling for this chat (required)",
        key="new_chat_name",
        placeholder="e.g. Panic, Stressed…"
    )
    start_disabled = not st.session_state.get("new_chat_name", "").strip()
    st.button(
        "➕ Start Chat",
        key="start_new_chat_btn",
        disabled=start_disabled,
        on_click=start_new_chat
    )
    if start_disabled:
        st.info("Please enter a name or topic for your chat before starting.")

session_sentiment = get_overall_sentiment(st.session_state.chat_history, llm)
st.sidebar.markdown(f"**Overall Mood:** {session_sentiment.capitalize() if session_sentiment else '-'}")

st.markdown(
    f"<h1 style='font-size:2.3rem;text-align:center;margin-top:10px;'>"
    f"{st.session_state.session_name or 'Untitled'}</h1>", unsafe_allow_html=True
)
display_chat(st.session_state.chat_history)

def handle_message_submit():
    user_input = st.session_state.user_input
    if not user_input.strip():
        return
    bot_response, input_sentiment, new_session_sentiment = get_chatbot_response(
        user_input, st.session_state.chat_history
    )
    st.session_state.chat_history.append({"sender": "You", "text": user_input, "sentiment": input_sentiment})
    st.session_state.chat_history.append({"sender": "Bot", "text": bot_response})
    save_session(st.session_state.session_id, st.session_state.chat_history)
    st.session_state.user_input = ""

st.text_input(
    "Type your message here",
    key="user_input",
    on_change=handle_message_submit
)
