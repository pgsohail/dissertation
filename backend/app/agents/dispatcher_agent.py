"""
Dispatcher / sender agent (demo): no SMS gateway — marks due reminder_logs as 'sent'.

Rows stay 'planned' until planned_send_at is in the past; then the next dispatcher run updates them.
"""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import select

import app.db.session as dbsession
from app.db.models import ReminderLog


def run_dispatcher_agent(now: datetime | None = None, max_to_send: int = 5000) -> dict:
    """
    Demo dispatcher/sender agent.

    Purpose:
    - Find reminders that are due (planned_send_at <= now) and still status='planned'
    - Mark them as 'sent' (demo mode; no SMS/email provider)
    """
    now = now or datetime.utcnow()
    db = dbsession.SessionLocal()
    try:
        due = (
            db.execute(
                select(ReminderLog)
                .where(ReminderLog.status == "planned")
                .where(ReminderLog.planned_send_at <= now)
                .limit(max_to_send)
            )
            .scalars()
            .all()
        )
        for r in due:
            r.status = "sent"
        db.commit()
        return {"ok": True, "sent": len(due), "checked_at": now.isoformat()}
    finally:
        db.close()

