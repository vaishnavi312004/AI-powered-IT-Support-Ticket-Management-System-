from sqlalchemy import inspect, text


def _column_names(inspector, table_name: str) -> set[str]:
    try:
        return {col["name"] for col in inspector.get_columns(table_name)}
    except Exception:
        return set()


def run_startup_migrations(engine) -> None:
    """Apply additive schema patches for existing databases.

    This is intentionally minimal and only adds missing columns needed by
    recently introduced features. It does not drop or rewrite existing data.
    """
    inspector = inspect(engine)

    with engine.begin() as conn:
        user_columns = _column_names(inspector, "users")
        if "phone_number" not in user_columns:
            conn.execute(text("ALTER TABLE users ADD COLUMN phone_number VARCHAR(30)"))
        if "address" not in user_columns:
            conn.execute(text("ALTER TABLE users ADD COLUMN address VARCHAR(255)"))
        if "date_of_birth" not in user_columns:
            conn.execute(text("ALTER TABLE users ADD COLUMN date_of_birth DATE"))
        if "profile_picture" not in user_columns:
            conn.execute(text("ALTER TABLE users ADD COLUMN profile_picture VARCHAR(512)"))

        ticket_columns = _column_names(inspector, "tickets")
        if "resolution_notes" not in ticket_columns:
            conn.execute(text("ALTER TABLE tickets ADD COLUMN resolution_notes TEXT"))