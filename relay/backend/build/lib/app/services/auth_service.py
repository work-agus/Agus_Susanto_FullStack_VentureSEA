from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends, Header, HTTPException

from app import config
from app.db import get_db, hash_password
from app.repositories import user_repo


def login(db, email: str, password: str) -> dict:
    user = user_repo.get_by_email(db, email)
    if user is None or user["password_hash"] != hash_password(password):
        raise HTTPException(status_code=401, detail="Wrong email or password")

    payload = {
        "sub": str(user["id"]),
        "role": user["role"],
        "team_id": user["team_id"],
        "exp": datetime.now(timezone.utc) + timedelta(days=config.JWT_TTL_DAYS),
    }
    token = jwt.encode(payload, config.JWT_SECRET, algorithm="HS256")
    return {
        "token": token,
        "user": {
            "id": user["id"],
            "name": user["name"],
            "role": user["role"],
            "team_id": user["team_id"],
        },
    }


def get_current_user(
    authorization: str | None = Header(default=None),
    db=Depends(get_db),
) -> dict:
    """Return the signed-in user as a dict: id, email, name, role, team_id."""
    user_id = None
    if authorization and authorization.lower().startswith("bearer "):
        token = authorization.split(" ", 1)[1]
        try:
            claims = jwt.decode(token, config.JWT_SECRET, algorithms=["HS256"])
            user_id = claims.get("sub")
        except Exception:
            user_id = None

    if user_id is None:
        raise HTTPException(status_code=401, detail="Not signed in")

    user = user_repo.get_by_id(db, user_id)
    if user is None:
        raise HTTPException(status_code=401, detail="Not signed in")
    return user
