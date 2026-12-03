def list_tickets(db, team_id: int | None = None, status: str | None = None) -> list[dict]:
    sql = "SELECT * FROM tickets WHERE 1=1"
    params: list = []
    if team_id is not None:
        sql += " AND team_id = ?"
        params.append(team_id)
    if status:
        sql += " AND status = ?"
        params.append(status)
    rows = db.execute(sql + " ORDER BY created_at DESC", params).fetchall()
    return [dict(r) for r in rows]


def search_tickets(
    db,
    query: str,
    team_id: int | None = None,
    status: str | None = None,
) -> list[dict]:
    escaped = query.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    sql = "SELECT * FROM tickets WHERE (title LIKE ? ESCAPE '\\' OR body LIKE ? ESCAPE '\\')"
    params: list = [f"%{escaped}%", f"%{escaped}%"]
    if team_id is not None:
        sql += " AND team_id = ?"
        params.append(team_id)
    if status:
        sql += " AND status = ?"
        params.append(status)
    rows = db.execute(sql, params).fetchall()
    return [dict(r) for r in rows]


def get_by_id(db, ticket_id: int) -> dict | None:
    row = db.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
    return dict(row) if row else None


def get_notes(db, ticket_id: int) -> list[dict]:
    rows = db.execute(
        "SELECT n.id, n.text, n.created_at, u.name AS author FROM notes n "
        "JOIN users u ON u.id = n.author_id WHERE n.ticket_id = ? ORDER BY n.id",
        (ticket_id,),
    ).fetchall()
    return [dict(r) for r in rows]


def add_note(db, ticket_id: int, author_id: int, text: str, created_at: str) -> None:
    db.execute(
        "INSERT INTO notes (ticket_id, author_id, text, created_at) VALUES (?, ?, ?, ?)",
        (ticket_id, author_id, text, created_at),
    )
    db.commit()


def close_ticket(db, ticket_id: int, reason: str) -> None:
    db.execute(
        "UPDATE tickets SET status = 'closed', close_reason = ? WHERE id = ?",
        (reason, ticket_id),
    )
    db.commit()
