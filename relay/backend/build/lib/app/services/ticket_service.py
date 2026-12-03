import urllib.request
from datetime import datetime, timezone

from fastapi import HTTPException

from app import config
from app.repositories import ticket_repo


def _team_filter(user: dict) -> int | None:
    return None if user["role"] == "admin" else user["team_id"]


def _check_team(user: dict, team_id: int) -> None:
    if user["role"] != "admin" and team_id != user["team_id"]:
        raise HTTPException(status_code=404, detail="Ticket not found")


def _notify(ticket_id: int) -> None:
    if not config.WEBHOOK_URL:
        return
    try:
        urllib.request.urlopen(f"{config.WEBHOOK_URL}?closed={ticket_id}", timeout=10)
    except Exception:
        pass


def list_tickets(db, user: dict, status: str | None = None) -> list[dict]:
    return ticket_repo.list_tickets(db, team_id=_team_filter(user), status=status)


def search_tickets(db, user: dict, query: str, status: str | None = None) -> list[dict]:
    return ticket_repo.search_tickets(db, query, team_id=_team_filter(user), status=status)


def get_ticket(db, user: dict, ticket_id: int) -> dict:
    ticket = ticket_repo.get_by_id(db, ticket_id)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    _check_team(user, ticket["team_id"])
    notes = ticket_repo.get_notes(db, ticket_id)
    return {**ticket, "notes": notes}


def add_note(db, user: dict, ticket_id: int, text: str) -> dict:
    ticket = ticket_repo.get_by_id(db, ticket_id)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    _check_team(user, ticket["team_id"])
    ticket_repo.add_note(
        db,
        ticket_id=ticket_id,
        author_id=user["id"],
        text=text,
        created_at=datetime.now(timezone.utc).isoformat(),
    )
    return {"ok": True}


def close_ticket(db, user: dict, ticket_id: int, reason: str) -> dict:
    ticket = ticket_repo.get_by_id(db, ticket_id)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    _check_team(user, ticket["team_id"])
    ticket_repo.close_ticket(db, ticket_id, reason)
    _notify(ticket_id)
    return {"ok": True}
