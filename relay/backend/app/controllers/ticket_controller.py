from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.db import get_db
from app.services import ticket_service
from app.services.auth_service import get_current_user

router = APIRouter(prefix="/tickets", tags=["tickets"])


class NoteRequest(BaseModel):
    text: str


class CloseRequest(BaseModel):
    reason: str


@router.get("")
async def list_tickets(
    status: str | None = None,
    user=Depends(get_current_user),
    db=Depends(get_db),
):
    return ticket_service.list_tickets(db, user, status=status)


@router.get("/search")
async def search_tickets(
    q: str,
    user=Depends(get_current_user),
    db=Depends(get_db),
):
    return ticket_service.search_tickets(db, user, query=q)


@router.get("/{ticket_id}")
async def get_ticket(
    ticket_id: int,
    user=Depends(get_current_user),
    db=Depends(get_db),
):
    return ticket_service.get_ticket(db, user, ticket_id)


@router.post("/{ticket_id}/notes")
async def add_note(
    ticket_id: int,
    body: NoteRequest,
    user=Depends(get_current_user),
    db=Depends(get_db),
):
    return ticket_service.add_note(db, user, ticket_id, body.text)


@router.post("/{ticket_id}/close")
async def close_ticket(
    ticket_id: int,
    body: CloseRequest,
    user=Depends(get_current_user),
    db=Depends(get_db),
):
    return ticket_service.close_ticket(db, user, ticket_id, body.reason)
