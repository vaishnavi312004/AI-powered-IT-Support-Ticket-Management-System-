import joblib
from app.core.config import get_settings

settings = get_settings()

# Load sentiment model once
sentiment_model = joblib.load(settings.ai_sentiment_model_path)


def predict_sentiment(text: str) -> str:
    """
    Predict sentiment for given text
    Returns: 'negative' or 'neutral'
    """
    return sentiment_model.predict([text])[0]
