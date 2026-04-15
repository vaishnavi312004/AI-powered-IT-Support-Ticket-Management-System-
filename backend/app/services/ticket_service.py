from datetime import date, datetime

from fastapi import HTTPException, status
from sqlalchemy import and_, func, select, update
from sqlalchemy.orm import Session

from app.models.agent_profile import AgentProfile
from app.models.knowledge_base import KnowledgeBase
from app.models.ticket import Ticket
from app.models.user import User
from app.schemas.ticket import TicketSuggestionResponse, TicketUpdateStatusRequest
from app.services.ai_service import analyze_ticket

from app.services.ai_service import analyze_ticket


try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    SKLEARN_AVAILABLE = True
except Exception:
    TfidfVectorizer = None
    cosine_similarity = None
    SKLEARN_AVAILABLE = False


VALID_STATUS = {"OPEN", "IN_PROGRESS", "CLOSED"}


def _parse_skills(raw: str | None) -> set[str]:
    if not raw:
        return set()
    return {item.strip().lower() for item in raw.split(",") if item.strip()}


def _next_daily_sequence(db: Session, ticket_date: date) -> int:
    max_seq = db.scalar(select(func.max(Ticket.daily_sequence)).where(Ticket.ticket_date == ticket_date))
    return (max_seq or 0) + 1


def build_ticket_number(ticket: Ticket) -> str:
    return f"{ticket.ticket_date.strftime('%Y%m%d')}-{ticket.daily_sequence:04d}"


def suggest_solution_from_knowledge_base(db: Session, text: str) -> TicketSuggestionResponse:
    analysis = analyze_ticket(text)
    preferred_category = analysis["category"]

    if not SKLEARN_AVAILABLE:
        return TicketSuggestionResponse(match_found=False, category=preferred_category)

    entries = db.scalars(select(KnowledgeBase).where(KnowledgeBase.category == preferred_category)).all()
    if not entries:
        entries = db.scalars(select(KnowledgeBase)).all()
    if not entries:
        return TicketSuggestionResponse(match_found=False, category=preferred_category)

    corpus = [entry.issue_text for entry in entries] + [text]
    vectorizer = TfidfVectorizer(stop_words="english")
    matrix = vectorizer.fit_transform(corpus)
    query_vector = matrix[-1]
    kb_vectors = matrix[:-1]
    similarities = cosine_similarity(query_vector, kb_vectors).flatten()

    best_idx = int(similarities.argmax())
    best_score = float(similarities[best_idx])
    if best_score < 0.35:
        return TicketSuggestionResponse(match_found=False, confidence=best_score, category=preferred_category)

    best_entry = entries[best_idx]
    return TicketSuggestionResponse(
        match_found=True,
        suggested_solution=best_entry.solution_text,
        confidence=best_score,
        category=best_entry.category,
    )


def _candidate_agents(db: Session, category: str) -> list[tuple[User, AgentProfile]]:
    agents = db.execute(
        select(User, AgentProfile)
        .join(AgentProfile, AgentProfile.user_id == User.id)
        .where(User.role == "agent")
    ).all()
    required_skill = category.lower().strip()
    return [
        (user, profile)
        for user, profile in agents
        if required_skill in _parse_skills(profile.skills)
    ]


def _agent_metrics(db: Session, agent_id: int) -> tuple[int, float]:
    active_count = db.scalar(
        select(func.count(Ticket.id)).where(
            Ticket.assigned_agent_id == agent_id,
            Ticket.status.in_(["OPEN", "IN_PROGRESS"]),
        )
    )
    avg_resolution_hours = db.scalar(
        select(func.avg(func.extract("epoch", Ticket.resolved_at - Ticket.assigned_at) / 3600.0)).where(
            Ticket.assigned_agent_id == agent_id,
            Ticket.status == "CLOSED",
            Ticket.assigned_at.is_not(None),
            Ticket.resolved_at.is_not(None),
        )
    )
    return int(active_count or 0), float(avg_resolution_hours or 999999.0)


def _pick_best_agent(db: Session, category: str) -> User | None:
    candidates = _candidate_agents(db, category)
    if not candidates:
        return None

    ranked: list[tuple[int, float, User]] = []
    for user, _ in candidates:
        active_count, avg_resolution_hours = _agent_metrics(db, user.id)
        ranked.append((active_count, avg_resolution_hours, user))

    ranked.sort(key=lambda item: (item[0], item[1]))
    return ranked[0][2]


def create_ticket(db: Session, user: User, text: str) -> Ticket:
    analysis = analyze_ticket(text)
    today = date.today()
    assigned_agent = _pick_best_agent(db, analysis["category"])

    ticket = Ticket(
        user_id=user.id,
        text=text,
        ticket_date=today,
        daily_sequence=_next_daily_sequence(db, today),
        category=analysis["category"],
        sentiment=analysis["sentiment"],
        priority=analysis["priority"],
        assigned_agent_id=assigned_agent.id if assigned_agent else None,
        status="IN_PROGRESS" if assigned_agent else "OPEN",
        assigned_at=datetime.utcnow() if assigned_agent else None,
    )
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return ticket


def claim_ticket(db: Session, ticket_id: int, agent: User) -> Ticket:
    stmt = (
        update(Ticket)
        .where(
            and_(
                Ticket.id == ticket_id,
                Ticket.status == "OPEN",
                Ticket.assigned_agent_id.is_(None),
            )
        )
        .values(
            assigned_agent_id=agent.id,
            assigned_at=datetime.utcnow(),
            status="IN_PROGRESS",
        )
    )
    result = db.execute(stmt)
    if result.rowcount == 0:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ticket is already claimed or not open",
        )

    db.commit()
    ticket = db.get(Ticket, ticket_id)
    return ticket


def update_ticket_status(db: Session, ticket: Ticket, actor: User, payload: TicketUpdateStatusRequest) -> Ticket:
    new_status = payload.status.upper()
    if new_status not in VALID_STATUS:
        raise HTTPException(status_code=400, detail="Invalid status")

    if actor.role == "agent":
        if ticket.assigned_agent_id != actor.id:
            raise HTTPException(status_code=403, detail="You can only update your assigned tickets")
        if new_status == "OPEN":
            raise HTTPException(status_code=400, detail="Agent cannot move ticket back to OPEN")

    if new_status == "CLOSED" and ticket.status != "IN_PROGRESS":
        raise HTTPException(status_code=400, detail="Ticket must be in progress before closing")

    if new_status == "CLOSED" and not (payload.resolution_notes or ticket.resolution_notes):
        raise HTTPException(status_code=400, detail="Resolution notes are required to close a ticket")

    ticket.status = new_status
    if new_status == "IN_PROGRESS" and ticket.assigned_at is None:
        ticket.assigned_at = datetime.utcnow()
    if new_status == "CLOSED":
        if payload.resolution_notes:
            ticket.resolution_notes = payload.resolution_notes
        ticket.resolved_at = datetime.utcnow()
    elif payload.resolution_notes:
        ticket.resolution_notes = payload.resolution_notes

    db.add(ticket)
    db.commit()
    db.refresh(ticket)

    if new_status == "CLOSED":
        existing_entry = db.scalar(
            select(KnowledgeBase).where(KnowledgeBase.created_from_ticket_id == ticket.id)
        )
        if not existing_entry:
            kb_entry = KnowledgeBase(
                issue_text=ticket.text,
                solution_text=ticket.resolution_notes or "Resolved by support team.",
                category=ticket.category,
                created_from_ticket_id=ticket.id,
            )
            db.add(kb_entry)

        if ticket.assigned_agent_id is not None:
            agent_profile = db.get(AgentProfile, ticket.assigned_agent_id)
            if agent_profile:
                agent_profile.tickets_resolved_count += 1
                db.add(agent_profile)

        db.commit()

    return ticket
