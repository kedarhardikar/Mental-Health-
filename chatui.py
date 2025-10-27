import streamlit as st

def display_chat(chat_history):
    for msg in chat_history:
        sender = msg.get("sender", "User")
        text = msg.get("text", "")
        if sender == "You":
            st.markdown(
                f"<div style='background:#b9fbc0;color:#161a1e;padding:15px 20px;"
                f"margin-left:auto;margin-bottom:12px;border-radius:12px;"
                f"max-width:70%;text-align:right;font-size:1.15em;font-weight:500'>"
                f"{text}</div>", unsafe_allow_html=True
            )
        else:
            st.markdown(
                f"<div style='background:#f1f1f6;color:#222;padding:15px 20px;"
                f"margin-right:auto;margin-bottom:12px;border-radius:12px;"
                f"max-width:70%;text-align:left;font-size:1.15em;font-weight:500'>"
                f"{text}</div>", unsafe_allow_html=True
            )
