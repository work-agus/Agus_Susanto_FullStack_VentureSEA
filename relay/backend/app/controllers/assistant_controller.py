from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.db import get_db
from app.llm import LLMClient, get_llm
from app.services import assistant_service
from app.services.auth_service import get_current_user

router = APIRouter(prefix="/assistant", tags=["assistant"])


class ChatRequest(BaseModel):
    message: str
    conversation_id: str | None = None


class ConfirmRequest(BaseModel):
    action_id: str
    approve: bool


@router.post("/chat")
async def chat(
    body: ChatRequest,
    user=Depends(get_current_user),
    llm: LLMClient = Depends(get_llm),
    db=Depends(get_db),
):
    return await assistant_service.chat(
        db=db,
        user=user,
        llm=llm,
        message=body.message,
        conversation_id=body.conversation_id,
    )


@router.post("/confirm")
async def confirm(
    body: ConfirmRequest,
    user=Depends(get_current_user),
    db=Depends(get_db),
):
    return assistant_service.confirm_action(db, user, body.action_id, body.approve)


@router.get("/audit")
async def audit(
    user=Depends(get_current_user),
    db=Depends(get_db),
):
    return assistant_service.list_audit(db, user)
