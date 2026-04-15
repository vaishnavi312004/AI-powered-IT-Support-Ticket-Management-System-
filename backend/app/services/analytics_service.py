from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from app.models.ticket import Ticket
from app.models.user import User


def _trend_query(db: Session, date_expr: str):
    sql = text(
        f"""
        SELECT {date_expr} AS bucket, COUNT(*) AS count
        FROM tickets
        GROUP BY {date_expr}
        ORDER BY {date_expr}
        """
    )
    return [{"bucket": str(row.bucket), "count": int(row.count)} for row in db.execute(sql)]


def get_analytics(db: Session) -> dict:
    solved = db.execute(
        select(
            User.id.label("agent_id"),
            User.name.label("agent_name"),
            func.count(Ticket.id).label("solved_count"),
        )
        .join(Ticket, Ticket.assigned_agent_id == User.id)
        .where(Ticket.status == "CLOSED", User.role == "agent")
        .group_by(User.id, User.name)
        .order_by(func.count(Ticket.id).desc())
    ).all()

    
    workload = db.execute(
    select(
        User.id.label("agent_id"),
        User.name.label("agent_name"),
        func.count(Ticket.id).label("open_or_in_progress_count"),
    )
    .outerjoin(
        Ticket,
        (Ticket.assigned_agent_id == User.id)
        & (Ticket.status.in_(["OPEN", "IN_PROGRESS"]))
    )
    .where(User.role == "agent")
    .group_by(User.id, User.name)
    .order_by(func.count(Ticket.id).desc())
    ).all()


    avg_resolution_hours = db.scalar(
        select(
            func.avg(
                func.extract("epoch", Ticket.resolved_at - Ticket.assigned_at) / 3600.0
            )
        ).where(Ticket.status == "CLOSED", Ticket.assigned_at.is_not(None), Ticket.resolved_at.is_not(None))
    )

    open_count = db.scalar(select(func.count(Ticket.id)).where(Ticket.status != "CLOSED")) or 0
    closed_count = db.scalar(select(func.count(Ticket.id)).where(Ticket.status == "CLOSED")) or 0

    return {
        "solved_per_agent": [dict(row._mapping) for row in solved],
        "workload_distribution": [dict(row._mapping) for row in workload],
        "tickets_per_day": _trend_query(db, "DATE(created_at)"),
        "weekly_trend": _trend_query(db, "TO_CHAR(DATE_TRUNC('week', created_at), 'IYYY-IW')"),
        "monthly_trend": _trend_query(db, "TO_CHAR(DATE_TRUNC('month', created_at), 'YYYY-MM')"),
        "open_vs_closed": {"open": int(open_count), "closed": int(closed_count)},
        "average_resolution_hours": float(avg_resolution_hours or 0.0),
    }
