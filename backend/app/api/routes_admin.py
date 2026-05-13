from flask import Blueprint, jsonify, request
import json
from datetime import datetime
import threading
from sqlalchemy import select

from app.api.deps import require_auth
import app.db.session as dbsession
from app.db.models import User
from app.core.security import hash_password
from app.db.models_agent_runs import AgentRun
from app.core.config import settings
from app.agents.prediction_agent import run_prediction_agent
from app.agents.reminder_agent import run_reminder_agent
from app.agents.dispatcher_agent import run_dispatcher_agent
from app.ml.train import train_and_register_best_model

admin_bp = Blueprint("admin", __name__)


@admin_bp.get("/users")
@require_auth(roles=["admin"])
def list_users(user):
    db = dbsession.SessionLocal()
    try:
        rows = db.execute(select(User).order_by(User.username)).scalars().all()
        return jsonify(
            {
                "items": [
                    {"id": u.id, "username": u.username, "role": u.role, "created_at": u.created_at.isoformat()}
                    for u in rows
                ]
            }
        )
    finally:
        db.close()


@admin_bp.post("/users")
@require_auth(roles=["admin"])
def create_user(user):
    body = request.get_json(silent=True) or {}
    username = (body.get("username") or "").strip()
    password = body.get("password") or ""
    role = (body.get("role") or "").strip()
    if role not in ("admin", "scheduler", "analyst"):
        return jsonify({"error": "invalid_role"}), 400
    if not username or not password:
        return jsonify({"error": "missing_fields"}), 400

    db = dbsession.SessionLocal()
    try:
        existing = db.execute(select(User).where(User.username == username)).scalar_one_or_none()
        if existing:
            return jsonify({"error": "username_taken"}), 409
        u = User(username=username, password_hash=hash_password(password), role=role)
        db.add(u)
        db.commit()
        return jsonify({"id": u.id, "username": u.username, "role": u.role})
    finally:
        db.close()


def _run_job(run_id: int, job: str) -> None:
    """
    Background worker: executes one agent (or train) and writes result_json / status on AgentRun.

    Used by POST /api/admin/agents/run so the HTTP request returns immediately while work continues.
    """
    db = dbsession.SessionLocal()
    try:
        run = db.get(AgentRun, run_id)
        if run is None:
            return
        try:
            if job == "prediction":
                result = run_prediction_agent(models_dir=settings.MODELS_DIR)
            elif job == "reminder":
                result = run_reminder_agent()
            elif job == "dispatcher":
                result = run_dispatcher_agent()
            elif job == "both":
                result = {
                    "prediction": run_prediction_agent(models_dir=settings.MODELS_DIR),
                    "reminder": run_reminder_agent(),
                }
            elif job == "all":
                result = {
                    "train": None,
                    "prediction": run_prediction_agent(models_dir=settings.MODELS_DIR),
                    "reminder": run_reminder_agent(),
                    "dispatcher": run_dispatcher_agent(),
                }
            elif job == "train":
                result = train_and_register_best_model(models_dir=settings.MODELS_DIR)
            else:
                raise ValueError("invalid_job")

            run.status = "ok"
            run.finished_at = datetime.utcnow()
            run.result_json = json.dumps(result)
            db.commit()
        except Exception as e:
            run.status = "error"
            run.finished_at = datetime.utcnow()
            run.error = str(e)
            db.commit()
    finally:
        db.close()


@admin_bp.post("/agents/run")
@require_auth(roles=["admin"])
def run_agents(user):
    body = request.get_json(silent=True) or {}
    job = body.get("job") or "both"  # prediction|reminder|dispatcher|both|all|train
    if job not in ("prediction", "reminder", "dispatcher", "both", "all", "train"):
        return jsonify({"error": "invalid_job"}), 400

    db = dbsession.SessionLocal()
    try:
        run = AgentRun(agent_name=job, status="running")
        db.add(run)
        db.commit()

        t = threading.Thread(target=_run_job, args=(run.id, job), daemon=True)
        t.start()
        return jsonify({"run_id": run.id, "status": run.status})
    finally:
        db.close()


@admin_bp.get("/agents/latest")
@require_auth(roles=["admin", "scheduler", "analyst"])
def latest_agent_runs(user):
    db = dbsession.SessionLocal()
    try:
        rows = (
            db.execute(select(AgentRun).order_by(AgentRun.started_at.desc()).limit(20))
            .scalars()
            .all()
        )
        items = []
        for r in rows:
            items.append(
                {
                    "id": r.id,
                    "agent_name": r.agent_name,
                    "status": r.status,
                    "started_at": r.started_at.isoformat(),
                    "finished_at": r.finished_at.isoformat() if r.finished_at else None,
                    "result": json.loads(r.result_json) if r.result_json else None,
                    "error": r.error,
                }
            )
        return jsonify({"items": items})
    finally:
        db.close()


@admin_bp.get("/agents/runs/<int:run_id>")
@require_auth(roles=["admin", "scheduler", "analyst"])
def get_agent_run(user, run_id: int):
    db = dbsession.SessionLocal()
    try:
        r = db.get(AgentRun, run_id)
        if r is None:
            return jsonify({"error": "not_found"}), 404
        return jsonify(
            {
                "id": r.id,
                "agent_name": r.agent_name,
                "status": r.status,
                "started_at": r.started_at.isoformat(),
                "finished_at": r.finished_at.isoformat() if r.finished_at else None,
                "result": json.loads(r.result_json) if r.result_json else None,
                "error": r.error,
            }
        )
    finally:
        db.close()

