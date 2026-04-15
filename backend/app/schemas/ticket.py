from datetime import date, datetime

from pydantic import BaseModel


class TicketCreateRequest(BaseModel):
    text: str


class TicketUpdateStatusRequest(BaseModel):
    status: str
    resolution_notes: str | None = None


class TicketSuggestionRequest(BaseModel):
    text: str


class TicketSuggestionResponse(BaseModel):
    match_found: bool
    suggested_solution: str | None = None
    confidence: float = 0.0
    category: str | None = None


class TicketResponse(BaseModel):
    id: int
    ticket_date: date
    daily_sequence: int
    ticket_number: str = ""
    user_id: int
    requester_name: str | None = None
    assigned_agent_id: int | None
    assigned_agent_name: str | None = None
    text: str
    category: str
    sentiment: str
    priority: str
    status: str
    resolution_notes: str | None
    created_at: datetime
    assigned_at: datetime | None
    resolved_at: datetime | None

    class Config:
        from_attributes = True


class TicketSummaryResponse(BaseModel):
    id: int
    ticket_number: str
    status: str
    priority: str
    category: str
    assigned_agent_id: int | None
