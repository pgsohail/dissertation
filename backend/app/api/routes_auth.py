from flask import Blueprint, jsonify, request
from sqlalchemy import select

from app.core.security import verify_password, create_access_token
import app.db.session as dbsession
from app.db.models import User
from app.api.deps import require_auth

auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/login")
def login():
    body = request.get_json(silent=True) or {}
    username = (body.get("username") or "").strip()
    password = body.get("password") or ""
    if not username or not password:
        return jsonify({"error": "missing_credentials"}), 400

    db = dbsession.SessionLocal()
    try:
        user = db.execute(select(User).where(User.username == username)).scalar_one_or_none()
        if user is None or not verify_password(password, user.password_hash):
            return jsonify({"error": "invalid_credentials"}), 401
        token = create_access_token({"sub": str(user.id), "role": user.role, "username": user.username})
        return jsonify({"access_token": token, "role": user.role, "username": user.username})
    finally:
        db.close()


@auth_bp.get("/me")
@require_auth(roles=["admin", "scheduler", "analyst"])
def me(current_user):
    return jsonify(
        {
            "id": current_user.id,
            "username": current_user.username,
            "role": current_user.role,
        }
    )

