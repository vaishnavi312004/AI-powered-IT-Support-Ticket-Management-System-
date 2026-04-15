from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.core.deps import get_current_user, require_roles
from app.db.session import get_db
from app.models.ticket import Ticket
from app.models.user import User
from app.schemas.ticket import (
    TicketCreateRequest,
    TicketResponse,
    TicketSuggestionRequest,
    TicketSuggestionResponse,
    TicketUpdateStatusRequest,
)
from app.services.ticket_service import (
    build_ticket_number,
    claim_ticket,
    create_ticket,
    suggest_solution_from_knowledge_base,
    update_ticket_status,
)

router = APIRouter()


def _to_response(ticket: Ticket) -> TicketResponse:
    obj = TicketResponse.model_validate(ticket)
    obj.ticket_number = build_ticket_number(ticket)
    obj.requester_name = ticket.requester.name if ticket.requester else None
    obj.assigned_agent_name = ticket.assigned_agent.name if ticket.assigned_agent else None
    return obj


@router.post("", response_model=TicketResponse)
def create_user_ticket(
    payload: TicketCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("user")),
):
    ticket = create_ticket(db, current_user, payload.text)
    return _to_response(ticket)


@router.post("/suggest-solution", response_model=TicketSuggestionResponse)
def suggest_solution(
    payload: TicketSuggestionRequest,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("user")),
):
    return suggest_solution_from_knowledge_base(db, payload.text)


@router.get("", response_model=list[TicketResponse])
def list_tickets(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    base_query = (
        select(Ticket)
        .options(joinedload(Ticket.requester), joinedload(Ticket.assigned_agent))
        .order_by(Ticket.created_at.desc())
    )

    if current_user.role == "user":
        tickets = db.scalars(base_query.where(Ticket.user_id == current_user.id)).all()
    elif current_user.role == "agent":
        tickets = db.scalars(base_query).all()
    else:
        tickets = db.scalars(base_query).all()

    return [_to_response(t) for t in tickets]


@router.post("/{ticket_id}/claim", response_model=TicketResponse)
def claim_open_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("agent")),
):
    ticket = claim_ticket(db, ticket_id, current_user)
    return _to_response(ticket)


@router.patch("/{ticket_id}/status", response_model=TicketResponse)
def update_status(
    ticket_id: int,
    payload: TicketUpdateStatusRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ticket = db.get(Ticket, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    if current_user.role == "user":
        raise HTTPException(status_code=403, detail="Users cannot update ticket status")
    if current_user.role == "admin":
        raise HTTPException(status_code=403, detail="Admins cannot work on tickets")

    updated = update_ticket_status(db, ticket, current_user, payload)
    return _to_response(updated)
