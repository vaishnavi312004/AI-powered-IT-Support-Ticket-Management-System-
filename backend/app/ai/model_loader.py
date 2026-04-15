from pathlib import Path

import joblib

from app.core.config import get_settings


class TicketAIModel:
    def __init__(self):
        settings = get_settings()
        self.model_path = Path(settings.ai_model_path)
        self.vectorizer_path = Path(settings.ai_vectorizer_path)

        self.model = None
        self.vectorizer = None
        self.available = False
        self._load()

    def _load(self):
        if self.model_path.exists() and self.vectorizer_path.exists():
            self.model = joblib.load(self.model_path)
            self.vectorizer = joblib.load(self.vectorizer_path)
            self.available = True

    def predict_category(self, text: str) -> str:
        if not self.available:
            return "Specialized"
        vec = self.vectorizer.transform([text])
        pred = self.model.predict(vec)[0]
        return str(pred)


ai_model = TicketAIModel()
