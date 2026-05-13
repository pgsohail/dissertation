from __future__ import annotations

from functools import wraps
from typing import Callable

from flask import request, jsonify
from sqlalchemy.orm import Session

from app.core.security import decode_token
import app.db.session as dbsession
from app.db.models import User


def get_current_user() -> User | None:
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        return None
    token = auth.split(" ", 1)[1].strip()
    try:
        payload = decode_token(token)
    except Exception:
        return None
    user_id = payload.get("sub")
    if not user_id:
        return None
    db: Session = dbsession.SessionLocal()
    try:
        return db.get(User, int(user_id))
    finally:
        db.close()


def require_auth(roles: list[str] | None = None) -> Callable:
    def decorator(fn: Callable) -> Callable:
        @wraps(fn)
        def wrapper(*args, **kwargs):
            user = get_current_user()
            if user is None:
                return jsonify({"error": "unauthorized"}), 401
            if roles is not None and user.role not in roles:
                return jsonify({"error": "forbidden"}), 403
            return fn(user, *args, **kwargs)

        return wrapper

    return decorator

