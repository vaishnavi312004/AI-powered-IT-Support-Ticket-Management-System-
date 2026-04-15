from pydantic import BaseModel


class ChatbotRequest(BaseModel):
    ticket_id: int
    question: str


class ChatbotResponse(BaseModel):
    answer: str


class AdminChatbotRequest(BaseModel):
    question: str


class AdminChatbotResponse(BaseModel):
    answer: str
