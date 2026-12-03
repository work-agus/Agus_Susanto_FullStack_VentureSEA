from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.db import get_db
from app.services import auth_service

router = APIRouter(prefix="/auth", tags=["auth"])


class LoginRequest(BaseModel):
    email: str
    password: str


@router.post("/login")
def login(body: LoginRequest, db=Depends(get_db)):
    return auth_service.login(db, body.email, body.password)
