"""
Reminder agent: reads appointment + prediction pairs, applies category-based offsets
(see _schedule_for_category), and inserts ReminderLog rows with status='planned'.

The dispatcher agent is separate: it flips due rows to 'sent' when planned_send_at <= now.
"""
from __future__ import annotations

from datetime import datetime, timedelta

from sqlalchemy import select, desc

import app.db.session as dbsession
from app.db.models import Appointment, Prediction, ReminderLog


def _schedule_for_category(category: str) -> tuple[list[timedelta], bool]:
    """
    Proposal defaults:
    - low: 48 hours
    - medium: 7 days + 48 hours
    - high: 14 days + 7 days + 48 hours + phone-call flag
    """
    if category == "low":
        return ([timedelta(hours=48)], False)
    if category == "medium":
        return ([timedelta(days=7), timedelta(hours=48)], False)
    return ([timedelta(days=14), timedelta(days=7), timedelta(hours=48)], True)


def run_reminder_agent() -> dict:
    db = dbsession.SessionLocal()
    try:
        # Prioritise high-risk cases when creating reminder slots (cap for performance).
        rows = (
            db.execute(
                select(Appointment, Prediction)
                .join(Prediction, Prediction.appointment_id == Appointment.id)
                .order_by(desc(Prediction.risk_score))
                .limit(20000)
            )
            .all()
        )

        created = 0
        for appt, pred in rows:
            offsets, flag_phone = _schedule_for_category(pred.risk_category)
            for offset in offsets:
                # Absolute clock time when this reminder should fire (dispatcher compares to UTC now).
                planned_send_at = appt.appointment_datetime - offset
                existing = db.execute(
                    select(ReminderLog).where(
                        ReminderLog.appointment_id == appt.id,
                        ReminderLog.planned_send_at == planned_send_at,
                    )
                ).scalar_one_or_none()
                if existing is not None:
                    continue
                db.add(
                    ReminderLog(
                        appointment_id=appt.id,
                        planned_send_at=planned_send_at,
                        channel="system",
                        template=f"{pred.risk_category}_standard",
                        status="planned",
                        notes="phone_call_flag" if flag_phone else None,
                        created_at=datetime.utcnow(),
                    )
                )
                created += 1

        db.commit()
        return {"ok": True, "created": created}
    finally:
        db.close()

