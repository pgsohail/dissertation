"""
Prediction agent: loads the latest registered model from model_runs, scores recent
appointments, and upserts rows in the predictions table (risk_score + risk_category).

Depends on: train-model having produced a joblib path that still exists on disk.
"""
from __future__ import annotations

import os
from datetime import datetime

import joblib
import pandas as pd
from sqlalchemy import select, desc

import app.db.session as dbsession
from app.db.models import Appointment, Prediction, ModelRun
from app.ml.features import FEATURE_COLUMNS


def _risk_category(p: float) -> str:
    """Map calibrated probability to three bands used by reminder scheduling rules."""
    if p < 0.30:
        return "low"
    if p < 0.60:
        return "medium"
    return "high"


def run_prediction_agent(models_dir: str) -> dict:
    db = dbsession.SessionLocal()
    try:
        # Latest successful training run decides which artifact to load.
        run = db.execute(select(ModelRun).order_by(desc(ModelRun.trained_at)).limit(1)).scalar_one_or_none()
        if run is None or not os.path.exists(run.artifact_path):
            return {"ok": False, "error": "no_model_found"}

        model = joblib.load(run.artifact_path)

        # Score appointments (MVP: latest N; keep it fast but large enough for dashboard)
        appts = (
            db.execute(select(Appointment).order_by(desc(Appointment.appointment_datetime)).limit(50000))
            .scalars()
            .all()
        )
        if not appts:
            return {"ok": True, "scored": 0}

        rows = []
        for a in appts:
            rows.append(
                {
                    "id": a.id,
                    "specialty": a.specialty,
                    "age_group": a.age_group,
                    "gender": a.gender,
                    "imd_quintile": a.imd_quintile,
                    "distance_km": a.distance_km,
                    "day_of_week": a.day_of_week,
                    "time_of_day_bucket": a.time_of_day_bucket,
                    "lead_time_days": a.lead_time_days,
                }
            )
        df = pd.DataFrame(rows)
        # Binary classifier: column index 1 is P(positive class) for this sklearn pipeline.
        proba = model.predict_proba(df[FEATURE_COLUMNS])[:, 1]

        scored = 0
        for a, p in zip(appts, proba):
            p = float(p)
            cat = _risk_category(p)
            existing = db.execute(select(Prediction).where(Prediction.appointment_id == a.id)).scalar_one_or_none()
            if existing is None:
                db.add(
                    Prediction(
                        appointment_id=a.id,
                        model_name=run.model_name,
                        risk_score=p,
                        risk_category=cat,
                        scored_at=datetime.utcnow(),
                    )
                )
                scored += 1
            else:
                existing.model_name = run.model_name
                existing.risk_score = p
                existing.risk_category = cat
                existing.scored_at = datetime.utcnow()
        db.commit()
        return {"ok": True, "scored": scored, "updated": len(appts) - scored}
    finally:
        db.close()

