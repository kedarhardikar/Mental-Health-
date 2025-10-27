from langchain_groq import ChatGroq
import os
from dotenv import load_dotenv

load_dotenv()

SENTIMENT_LIST = [
    "Positive", "Neutral", "Negative", "Anxious", "Sad", "Angry", "Hopeful", "Overwhelmed"
]
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
llm = ChatGroq(model="llama-3.3-70b-versatile", api_key=GROQ_API_KEY)

def tavily_search_tool(query):
    return f"Search result for: {query}"

def classify_sentiment_llm(user_message):
    prompt = (
        f"Given this message: '{user_message}', choose the most fitting sentiment/emotion "
        f"from this list: {', '.join(SENTIMENT_LIST)}. Respond only with one word from the list."
    )
    try:
        sentiment_response = llm.invoke(prompt)
        sentiment = getattr(sentiment_response, "content", str(sentiment_response)).strip().capitalize()
        if sentiment not in SENTIMENT_LIST:
            sentiment = "Neutral"
    except Exception:
        sentiment = "Neutral"
    return sentiment

def get_overall_sentiment(chat_history):
    sentiments = [msg.get('sentiment', 'Neutral') for msg in chat_history if msg['sender'] == "You"]
    if not sentiments:
        return "Neutral"
    return max(set(sentiments), key=sentiments.count)

def generate_llm_response(user_message, session_sentiment, chat_history):
    history_str = "\n".join([f"{msg['sender']}: {msg['text']}" for msg in chat_history])
    prompt = (
        f"User's overall mood is '{session_sentiment}'.\n"
        f"Chat history:\n{history_str}\n"
        f"User's message: {user_message}\n"
        "If the user needs factual info or references, you may use Tavily. If support is needed, "
        "offer coping strategies or empathy. Otherwise, answer helpfully."
    )
    try:
        response_obj = llm.invoke(prompt)
        response = getattr(response_obj, "content", str(response_obj)).strip()
    except Exception:
        response = "Sorry, I am having trouble processing that right now. Please try again later."
    return response

def get_chatbot_response(user_input, chat_history):
    sentiment = classify_sentiment_llm(user_input)
    overall_sentiment = get_overall_sentiment(
        chat_history + [{"sender": "You", "text": user_input, "sentiment": sentiment}]
    )
    response = generate_llm_response(user_input, overall_sentiment, chat_history)
    return response, sentiment, overall_sentiment
