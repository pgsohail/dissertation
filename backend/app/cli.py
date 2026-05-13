"""
Command-line entry point for the dissertation artefact (local reproducibility).

Typical first-time flow (from the `backend/` folder, with venv activated):
  1. python -m app.cli init-db       — create SQLite tables
  2. python -m app.cli seed-users    — admin / scheduler / analyst demo accounts
  3. python -m app.cli download-data — cache NHS landing pages / artefacts (best-effort)
  4. python -m app.cli build-dataset — generate or load appointments into SQLite
  5. python -m app.cli train-model   — train LogReg / RF / XGBoost; register best model
  6. python -m app.cli run-agents    — runs Prediction + Reminder only (no dispatcher)
  7. python -m app.cli run-server   — Flask API on http://127.0.0.1:5000

For full pipeline including Dispatcher (planned → sent), use the dashboard Agents page
or extend this script to call run_dispatcher_agent().
"""
from __future__ import annotations

import argparse
import json
import os

from app import create_app
from app.core.config import settings
import app.db.session as dbsession
from app.db.base import Base
from app.db.models import User
from app.db.models_agent_runs import AgentRun
from app.core.security import hash_password

from app.services.data_download import download_public_data
from app.services.dataset_build import build_dataset_and_load_db
from app.ml.train import train_and_register_best_model
from app.agents.prediction_agent import run_prediction_agent
from app.agents.reminder_agent import run_reminder_agent


def cmd_init_db(args):
    """Create all SQLAlchemy tables on the configured SQLite file (empty schema)."""
    dbsession.init_engine_and_session(settings.DATABASE_URL)
    os.makedirs(settings.MODELS_DIR, exist_ok=True)
    Base.metadata.create_all(bind=dbsession.engine)
    print("DB initialized.")


def cmd_seed_users(args):
    """Insert demo users with bcrypt password hashes (used by JWT login in the API)."""
    dbsession.init_engine_and_session(settings.DATABASE_URL)
    Base.metadata.create_all(bind=dbsession.engine)
    db = dbsession.SessionLocal()
    try:
        def upsert(username: str, password: str, role: str):
            u = db.query(User).filter(User.username == username).one_or_none()
            if u is None:
                u = User(username=username, password_hash=hash_password(password), role=role)
                db.add(u)
            else:
                u.password_hash = hash_password(password)
                u.role = role

        upsert("admin", "admin123", "admin")
        upsert("scheduler", "scheduler123", "scheduler")
        upsert("analyst", "analyst123", "analyst")
        db.commit()
        print("Seeded users: admin/scheduler/analyst")
    finally:
        db.close()


def cmd_download_data(args):
    """Best-effort download/cache of public NHS-related artefacts into data/raw."""
    os.makedirs(settings.DATA_DIR, exist_ok=True)
    download_public_data(settings.DATA_DIR)
    print("Download step finished.")


def cmd_build_dataset(args):
    """Build synthetic (or mapped) appointments and persist rows for training and scoring."""
    dbsession.init_engine_and_session(settings.DATABASE_URL)
    Base.metadata.create_all(bind=dbsession.engine)
    build_dataset_and_load_db(data_dir=settings.DATA_DIR, max_rows=args.max_rows)
    print("Dataset built + loaded into SQLite.")


def cmd_train_model(args):
    """Fit candidate models, pick best by F1, save joblib artifact + model_runs registry row."""
    dbsession.init_engine_and_session(settings.DATABASE_URL)
    Base.metadata.create_all(bind=dbsession.engine)
    out = train_and_register_best_model(models_dir=settings.MODELS_DIR)
    print(json.dumps(out, indent=2))


def cmd_run_agents(args):
    """Headless smoke test: score appointments then plan reminders (Dispatcher not included)."""
    dbsession.init_engine_and_session(settings.DATABASE_URL)
    Base.metadata.create_all(bind=dbsession.engine)
    pred = run_prediction_agent(models_dir=settings.MODELS_DIR)
    rem = run_reminder_agent()
    print(json.dumps({"prediction_agent": pred, "reminder_agent": rem}, indent=2))


def cmd_run_server(args):
    """Start Flask in debug mode; React dev server calls /api/* on this port."""
    app = create_app()
    app.run(host="127.0.0.1", port=5000, debug=True)


def main():
    parser = argparse.ArgumentParser(prog="dna-dashboard")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("init-db").set_defaults(func=cmd_init_db)
    sub.add_parser("seed-users").set_defaults(func=cmd_seed_users)
    sub.add_parser("download-data").set_defaults(func=cmd_download_data)

    p_build = sub.add_parser("build-dataset")
    p_build.add_argument("--max-rows", type=int, default=100000)
    p_build.set_defaults(func=cmd_build_dataset)

    sub.add_parser("train-model").set_defaults(func=cmd_train_model)
    sub.add_parser("run-agents").set_defaults(func=cmd_run_agents)
    sub.add_parser("run-server").set_defaults(func=cmd_run_server)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()

