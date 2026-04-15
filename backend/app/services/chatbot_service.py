from datetime import datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.ticket import Ticket
from app.models.user import User
from app.services.ai_service import call_llm_free


# -----------------------------
# Ticket Insight Bot (LLM + rules)
# -----------------------------
def answer_ticket_question(ticket: Ticket, question: str) -> str:
    q = question.lower().strip()

    # Rule-based fast answers
    if "summarize" in q:
        preview = ticket.text[:90].replace("\n", " ")
        return f"Ticket summary: {preview}..."

    if "why" in q and "priority" in q:
        return (
            f"Priority is {ticket.priority} because category is {ticket.category} "
            f"and sentiment is {ticket.sentiment}."
        )

    if "status" in q:
        return f"Current status is {ticket.status}."

    # LLM fallback (human-like)
    prompt = f"""
You are an IT support assistant.

Answer the user's question clearly and helpfully based on this ticket.

Ticket details:
- Issue: {ticket.text}
- Category: {ticket.category}
- Priority: {ticket.priority}
- Sentiment: {ticket.sentiment}
- Status: {ticket.status}

User question: {question}
"""

    return call_llm_free(prompt)


# -----------------------------
# Admin Analytics Helpers
# -----------------------------
def _extract_time_window(question: str) -> tuple[datetime, datetime, str]:
    now = datetime.utcnow()
    q = question.lower()

    if "today" in q:
        start = datetime(now.year, now.month, now.day)
        return start, now, "today"

    if "week" in q:
        start = now - timedelta(days=7)
        return start, now, "this week"

    start = now - timedelta(days=1)
    return start, now, "last 24 hours"


def _find_agent_from_question(db: Session, question: str) -> User | None:
    agents = db.scalars(select(User).where(User.role == "agent")).all()
    q = question.lower()

    best_match = None
    best_len = 0

    for agent in agents:
        name = agent.name.lower().strip()
        if name and name in q and len(name) > best_len:
            best_match = agent
            best_len = len(name)

    return best_match


def answer_admin_insight_question(db: Session, question: str) -> str:
    agent = _find_agent_from_question(db, question)
    if not agent:
        return "Please include an agent name so I can summarize their work."

    start, end, label = _extract_time_window(question)

    handled_count = db.scalar(
        select(func.count(Ticket.id)).where(
            Ticket.assigned_agent_id == agent.id,
            Ticket.assigned_at.is_not(None),
            Ticket.assigned_at >= start,
            Ticket.assigned_at <= end,
        )
    )

    closed_count = db.scalar(
        select(func.count(Ticket.id)).where(
            Ticket.assigned_agent_id == agent.id,
            Ticket.status == "CLOSED",
            Ticket.resolved_at.is_not(None),
            Ticket.resolved_at >= start,
            Ticket.resolved_at <= end,
        )
    )

    avg_resolution_hours = db.scalar(
        select(
            func.avg(
                func.extract("epoch", Ticket.resolved_at - Ticket.assigned_at) / 3600.0
            )
        ).where(
            Ticket.assigned_agent_id == agent.id,
            Ticket.status == "CLOSED",
            Ticket.assigned_at.is_not(None),
            Ticket.resolved_at.is_not(None),
            Ticket.resolved_at >= start,
            Ticket.resolved_at <= end,
        )
    )

    return (
        f"{agent.name} handled {int(handled_count or 0)} tickets and closed "
        f"{int(closed_count or 0)} {label}; average resolution time was "
        f"{float(avg_resolution_hours or 0.0):.2f} hours."
    )


# -----------------------------
# Main Chat Dispatcher
# -----------------------------
def handle_chat(
    message: str,
    role: str,
    db: Session | None = None,
    ticket: Ticket | None = None,
):
    role = role.lower()

    # USER: Ask Support AI (pre-ticket chatbot)
    if role == "user":
        prompt = f"""
You are an IT support assistant.
Help the user troubleshoot step by step in simple language.

User issue: {message}
"""
        return {"reply": call_llm_free(prompt)}

    # AGENT: Ticket Insight Bot
    if role == "agent":
        if ticket:
            return {"reply": answer_ticket_question(ticket, message)}
        return {"reply": "Assign a ticket to get assistance."}

    # ADMIN: Analytics chat (safe SQL + text)
    if role == "admin":
        if db:
            return {"reply": answer_admin_insight_question(db, message)}
        return {"reply": "Database access required."}

    return {"reply": "Invalid role"}
