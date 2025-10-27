import streamlit as st
from session_manager import list_sessions, load_session, create_session, save_session, rename_session
from chatui import display_chat
from response_pipeline import get_chatbot_response, get_overall_sentiment
import os

st.set_page_config(page_title="Mental Health Support Chatbot", layout="wide")

def load_session_by_id(session_id):
    st.session_state.session_id = session_id
    st.session_state.chat_history = load_session(session_id)
    st.session_state.session_name = st.session_state.chat_history[0]['text'] if st.session_state.chat_history else f"Chat {session_id[:6]}"

def delete_session_by_id(session_id):
    path = os.path.join("sessions", f"{session_id}.json")
    if os.path.exists(path):
        os.remove(path)
    if st.session_state.get("session_id") == session_id:
        st.session_state.session_id, st.session_state.chat_history, st.session_state.session_name = None, [], None

def set_session_name(session_id, name):
    rename_session(session_id, name)

# State initialization
if "session_id" not in st.session_state:
    st.session_state.session_id = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "user_input" not in st.session_state:
    st.session_state.user_input = ""
if "session_name" not in st.session_state:
    st.session_state.session_name = None

# Sidebar chat sessions with meaningful names
st.sidebar.title("🗂️ Your Chats")
sessions = list_sessions()
for sid, name in sessions:
    cols = st.sidebar.columns([8,2])
    with cols[0]:
        if st.sidebar.button(f"{name}", key=f"open_{sid}"):
            load_session_by_id(sid)
    with cols[1]:
        if st.sidebar.button("🗑️", key=f"del_{sid}"):
            delete_session_by_id(sid)

with st.sidebar.expander("Start a New Conversation", expanded=True):
    new_chat_placeholder = st.text_input("Name this chat", key="new_chat_name", placeholder="e.g. Feeling anxious…")
    if st.button("➕ Start Chat", key="start_new_chat_btn"):
        # Create with session name
        session_id, chat_history = create_session(name=new_chat_placeholder.strip() or "Untitled Chat")
        st.session_state.session_id = session_id
        st.session_state.chat_history = chat_history
        st.session_state.session_name = new_chat_placeholder.strip() or "Untitled Chat"
        st.session_state.user_input = ""

session_sentiment = get_overall_sentiment(st.session_state.chat_history)
st.sidebar.markdown(f"**Overall Mood:** {session_sentiment.capitalize() if session_sentiment else '-'}")

# Main UI
st.markdown(
    f"<h1 style='font-size:2.6rem;text-align:center;margin-top:10px;'>"
    f"{st.session_state.session_name or 'No Conversation Selected'}</h1>",
    unsafe_allow_html=True,
)
display_chat(st.session_state.chat_history)

def handle_message_submit():
    user_input = st.session_state.user_input
    if not user_input.strip():
        return
    chatbot_name = st.session_state.session_name
    user_is_first_message = len(st.session_state.chat_history) == 0

    bot_response, input_sentiment, new_session_sentiment = get_chatbot_response(
        user_input, st.session_state.chat_history
    )
    st.session_state.chat_history.append({"sender": "You", "text": user_input, "sentiment": input_sentiment})
    st.session_state.chat_history.append({"sender": "Bot", "text": bot_response})

    # Rename session based on first message if new
    if user_is_first_message:
        set_session_name(st.session_state.session_id, user_input.strip()[:50])

    save_session(st.session_state.session_id, st.session_state.chat_history)
    st.session_state.user_input = ""

st.text_input(
    "Type your message here",
    key="user_input",
    on_change=handle_message_submit
)
