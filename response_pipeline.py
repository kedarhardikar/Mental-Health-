

from langchain_groq import ChatGroq
from tavily import TavilyClient
import os
from dotenv import load_dotenv

load_dotenv()

SENTIMENT_LIST = [
    "Positive", "Neutral", "Negative", "Anxious", "Sad", "Angry", "Hopeful", "Overwhelmed"
]
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
# llm = ChatGroq(model="llama-3.3-70b-versatile", api_key=GROQ_API_KEY)
llm = ChatGroq(model="llama-3.3-70b-versatile", api_key=GROQ_API_KEY)

tavily_client = TavilyClient(api_key=TAVILY_API_KEY)

def tavily_search_tool(query: str):
    try:
        search_results = tavily_client.search(query, search_depth="advanced", max_results=3)
        context_with_links = ""
        for result in search_results['results']:
            context_with_links += f"{result['content']} [Learn more]({result['url']})\n\n"
        return context_with_links.strip()
    except Exception as e:
        return f"Error performing search: {e}"

def classify_sentiment_llm(user_message: str):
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

def get_overall_sentiment(chat_history, llm):
    if not chat_history:
        return "Neutral"
    user_texts = " ".join([msg['text'] for msg in chat_history if msg.get('sender') == "You"])
    prompt = (
        f"Given all these user messages: {user_texts}\n"
        f"From this list: {', '.join(SENTIMENT_LIST)}, pick the SINGLE overall mood that best matches the user's feelings across the session. Only output one word. Be strict—if any message indicates sadness, anxiety, or overwhelm, reflect that."
    )
    try:
        response = llm.invoke(prompt)
        sentiment = getattr(response, "content", "").strip().capitalize()
        return sentiment if sentiment in SENTIMENT_LIST else "Neutral"
    except Exception:
        return "Neutral"

def get_chat_topic(chat_history, llm):
    if not chat_history:
        return "Untitled"
    user_texts = " ".join([m["text"] for m in chat_history if m["sender"] == "You"])
    bot_texts = " ".join([m["text"] for m in chat_history if m["sender"] == "Bot"])
    all_text = user_texts + " " + bot_texts
    prompt = (
        f"Given these chat messages: {all_text}\n"
        "Suggest a chat title (2-5 words) that best summarizes the user's topic, emotion, or goal, NO punctuation."
    )
    try:
        title_response = llm.invoke(prompt)
        title = getattr(title_response, "content", "").strip().title()
        return title if title else "Untitled"
    except Exception:
        return "Untitled"

def generate_llm_response(user_message, session_sentiment, chat_history):
    search_decision_prompt = (
        f"Does the following user message require a web search for facts, data, or external information? "
        f"Message: '{user_message}'. Answer with only 'yes' or 'no'."
    )
    try:
        decision_response = llm.invoke(search_decision_prompt)
        decision = getattr(decision_response, "content", "no").strip().lower()
    except Exception:
        decision = "no"

    search_context = ""
    if decision == "yes":
        search_context = tavily_search_tool(user_message)

    history_str = "\n".join([f"{msg['sender']}: {msg['text']}" for msg in chat_history])
    final_prompt = (
        f"You are a compassionate and helpful mental health support assistant. "
        f"User's overall mood: '{session_sentiment}'.\nConversation History:\n{history_str}\nUser: {user_message}\n"
    )
    if search_context:
        final_prompt += (
            f"Use this additional information but DO NOT mention its source or that you performed a search.\n"
            f"{search_context}\n"
            f"If it's useful for extra learning, add a 'For further reading:' section with markdown links at the very end."
        )
    final_prompt += (
        "Respond naturally, using your own expertise. Prioritize empathy and helpfulness, never cite sources by name, and do not give medical advice."
    )
    try:
        final_response_obj = llm.invoke(final_prompt, temprature=0.7)
        response = getattr(final_response_obj, "content", "I am here for you. How can I help?").strip()
    except Exception as e:
        response = f"I'm having a little trouble right now, but I'm still here to listen. Error: {e}"
    return response

def get_chatbot_response(user_input, chat_history):
    sentiment = classify_sentiment_llm(user_input)
    overall_sentiment = get_overall_sentiment(
        chat_history + [{"sender": "You", "text": user_input, "sentiment": sentiment}], llm
    )
    response = generate_llm_response(user_input, overall_sentiment, chat_history)
    return response, sentiment, overall_sentiment
