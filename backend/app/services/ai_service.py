import os
import requests
from pathlib import Path
from dotenv import load_dotenv
from textblob import TextBlob

from app.ai.model_loader import ai_model
from app.ai.sentiment import predict_sentiment



env_path = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(dotenv_path=env_path)

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")



def normalize_category(raw: str) -> str:
    val = raw.lower()
    if "hardware" in val or "device" in val:
        return "Hardware"
    if "network" in val or "connectivity" in val:
        return "Network"
    if "software" in val or "application" in val:
        return "Software"
    if "security" in val:
        return "Security"
    return "Specialized"


def assign_priority(category: str, sentiment: str) -> str:
    sentiment = sentiment.lower()

    if sentiment == "negative" and category in {"Security", "Network"}:
        return "High"
    if sentiment in {"negative", "neutral"}:
        return "Medium"
    return "Low"


def analyze_ticket(text: str) -> dict:
    category = ai_model.predict_category(text)
    sentiment = predict_sentiment(text)
    priority = assign_priority(category, sentiment)

    return {
        "category": category,
        "sentiment": sentiment,
        "priority": priority,
    }



RESOLUTION_KEYWORDS = [
    "resolved",
    "fixed",
    "working fine",
    "works now",
    "issue solved",
    "no further help",
    "close the ticket",
    "no help needed",
    "thank you it is working",
    "it is working now",
    "problem solved",
]

def detect_resolution(text: str) -> bool:
    text = text.lower()
    return any(keyword in text for keyword in RESOLUTION_KEYWORDS)



def call_llm_free(prompt: str) -> str:
    response = requests.post(
        "http://localhost:11434/api/chat",
        json={
            "model": "llama3",
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You are an IT support assistant.\n\n"
                        "STRICT RULES:\n"
                        "- Ask at most ONE clarification question, only if necessary.\n"
                        "- Never repeat the same question.\n"
                        "- If the user indicates the issue is resolved, STOP and respond with a closing message only.\n"
                        "- Do NOT ask follow-up questions after resolution.\n"
                        "- If a solution has already been provided, do not continue diagnostics.\n\n"
                        "Keep responses concise, practical, and focused."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "stream": False
        },
        timeout=120,
    )

    response.raise_for_status()
    return response.json()["message"]["content"]




def handle_user_input(user_text: str, ticket_state: str = "diagnosing") -> dict:
    """
    Main entry point for chatbot responses.
    """

    #  STEP 1: Check if issue is already resolved
    if detect_resolution(user_text):
        return {
            "state": "closed",
            "response": (
                "✅ Glad to hear the issue has been resolved. "
                "I’m closing this request now. "
                "Have a great day!"
            )
        }

    # STEP 2: Call LLM only if NOT resolved
    bot_response = call_llm_free(user_text)

    return {
        "state": ticket_state,
        "response": bot_response
    }
