def get_by_email(db, email: str) -> dict | None:
    row = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    return dict(row) if row else None


def get_by_id(db, user_id: str | int) -> dict | None:
    row = db.execute(
        "SELECT id, email, name, role, team_id FROM users WHERE id = ?",
        (user_id,),
    ).fetchone()
    return dict(row) if row else None
