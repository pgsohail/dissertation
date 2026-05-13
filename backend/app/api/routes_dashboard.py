from __future__ import annotations

import json
from datetime import datetime

from flask import Blueprint, jsonify, request
from sqlalchemy import func, select, desc, Float, cast

from app.api.deps import require_auth
import app.db.session as dbsession
from app.db.models import Appointment, Prediction, ReminderLog, ModelRun

dashboard_bp = Blueprint("dashboard", __name__)


def _parse_dt(s: str | None) -> datetime | None:
    if not s:
        return None
    return datetime.fromisoformat(s.replace("Z", "+00:00")).replace(tzinfo=None)


def _slim_model_metrics(metrics: dict) -> dict:
    """
    Stored metrics_json can include ROC arrays for every candidate model (very large).
    The dashboard only needs scalars for the comparison table and a short ROC for the best model.
    """
    if not isinstance(metrics, dict):
        return {}
    out: dict = {"best": {}, "all": {}}
    best_src = metrics.get("best") if isinstance(metrics.get("best"), dict) else {}
    for k, v in best_src.items():
        if k != "roc_curve":
            out["best"][k] = v
    roc = best_src.get("roc_curve") if isinstance(best_src.get("roc_curve"), dict) else None
    if roc and isinstance(roc.get("fpr"), list) and isinstance(roc.get("tpr"), list):
        fpr, tpr = roc["fpr"], roc["tpr"]
        n = len(fpr)
        cap = 96
        if n > cap:
            step = max(1, n // cap)
            idx = list(range(0, n, step))
            out["best"]["roc_curve"] = {
                "fpr": [fpr[i] for i in idx],
                "tpr": [tpr[i] for i in idx],
            }
            thr = roc.get("thresholds")
            if isinstance(thr, list) and len(thr) == n:
                out["best"]["roc_curve"]["thresholds"] = [thr[i] for i in idx]
        else:
            out["best"]["roc_curve"] = roc

    all_src = metrics.get("all") if isinstance(metrics.get("all"), dict) else {}
    for name, m in all_src.items():
        if isinstance(m, dict):
            out["all"][name] = {k: v for k, v in m.items() if k != "roc_curve"}
        else:
            out["all"][name] = m
    return out


@dashboard_bp.get("/summary")
@require_auth(roles=["admin", "scheduler", "analyst"])
def summary(user):
    start = _parse_dt(request.args.get("start"))
    end = _parse_dt(request.args.get("end"))

    db = dbsession.SessionLocal()
    try:
        base = select(Appointment.id)
        if start:
            base = base.where(Appointment.appointment_datetime >= start)
        if end:
            base = base.where(Appointment.appointment_datetime < end)
        base_sq = base.subquery()

        total = db.execute(select(func.count()).select_from(base_sq)).scalar_one()

        with_pred = db.execute(
            select(func.count())
            .select_from(Appointment)
            .join(Prediction, Prediction.appointment_id == Appointment.id)
        ).scalar_one()

        avg_risk = db.execute(select(func.avg(Prediction.risk_score))).scalar_one()
        cat_counts = dict(
            db.execute(
                select(Prediction.risk_category, func.count())
                .group_by(Prediction.risk_category)
            ).all()
        )
        reminders_planned = db.execute(select(func.count()).select_from(ReminderLog)).scalar_one()
        reminders_sent = (
            db.execute(select(func.count()).select_from(ReminderLog).where(ReminderLog.status == "sent"))
            .scalar_one()
        )

        estimated_savings_gbp = 0.0
        if avg_risk is not None:
            estimated_savings_gbp = float(with_pred * float(avg_risk) * 165.0 * 0.15)

        return jsonify(
            {
                "total_appointments": int(total or 0),
                "appointments_scored": int(with_pred or 0),
                "avg_predicted_dna_risk": float(avg_risk) if avg_risk is not None else None,
                "risk_category_counts": {k: int(v) for k, v in cat_counts.items()},
                "reminders_planned": int(reminders_planned or 0),
                "reminders_sent": int(reminders_sent or 0),
                "estimated_savings_gbp": round(estimated_savings_gbp, 2),
            }
        )
    finally:
        db.close()


@dashboard_bp.get("/predictions")
@require_auth(roles=["admin", "scheduler", "analyst"])
def predictions(user):
    limit = int(request.args.get("limit", "200"))
    category = request.args.get("category")
    specialty = request.args.get("specialty")

    db = dbsession.SessionLocal()
    try:
        stmt = (
            select(
                Appointment.id,
                Appointment.appointment_datetime,
                Appointment.specialty,
                Appointment.age_group,
                Appointment.gender,
                Appointment.imd_quintile,
                Appointment.distance_km,
                Appointment.day_of_week,
                Appointment.time_of_day_bucket,
                Appointment.lead_time_days,
                Prediction.risk_score,
                Prediction.risk_category,
                Prediction.model_name,
                Prediction.scored_at,
            )
            .join(Prediction, Prediction.appointment_id == Appointment.id)
        )
        if category:
            stmt = stmt.where(Prediction.risk_category == category)
        if specialty:
            stmt = stmt.where(Appointment.specialty == specialty)
        stmt = stmt.order_by(desc(Prediction.risk_score)).limit(limit)
        rows = db.execute(stmt).all()
        return jsonify(
            {
                "items": [
                    {
                        "appointment_id": r.id,
                        "appointment_datetime": r.appointment_datetime.isoformat(),
                        "specialty": r.specialty,
                        "age_group": r.age_group,
                        "gender": r.gender,
                        "imd_quintile": r.imd_quintile,
                        "distance_km": r.distance_km,
                        "day_of_week": r.day_of_week,
                        "time_of_day_bucket": r.time_of_day_bucket,
                        "lead_time_days": r.lead_time_days,
                        "risk_score": float(r.risk_score),
                        "risk_category": r.risk_category,
                        "model_name": r.model_name,
                        "scored_at": r.scored_at.isoformat(),
                    }
                    for r in rows
                ]
            }
        )
    finally:
        db.close()


@dashboard_bp.get("/trends/dna-rate")
@require_auth(roles=["admin", "scheduler", "analyst"])
def dna_rate_trend(user):
    group_by = request.args.get("group_by", "week")  # week|day_of_week|specialty|age_group
    db = dbsession.SessionLocal()
    try:
        dna_expr = cast(Appointment.attended == False, Float)
        if group_by == "day_of_week":
            stmt = (
                select(
                    Appointment.day_of_week,
                    func.avg(dna_expr),
                )
                .where(Appointment.attended != None)
                .group_by(Appointment.day_of_week)
                .order_by(Appointment.day_of_week)
            )
            rows = db.execute(stmt).all()
            return jsonify(
                {"series": [{"key": int(k), "dna_rate": float(v or 0)} for k, v in rows]}
            )

        if group_by in ("specialty", "age_group"):
            col = Appointment.specialty if group_by == "specialty" else Appointment.age_group
            stmt = (
                select(col, func.avg(dna_expr))
                .where(Appointment.attended != None)
                .group_by(col)
                .order_by(desc(func.count()))
                .limit(20)
            )
            rows = db.execute(stmt).all()
            return jsonify(
                {"series": [{"key": str(k), "dna_rate": float(v or 0)} for k, v in rows]}
            )

        stmt = (
            select(
                func.strftime("%Y-%W", Appointment.appointment_datetime),
                func.avg(dna_expr),
            )
            .where(Appointment.attended != None)
            .group_by(func.strftime("%Y-%W", Appointment.appointment_datetime))
            .order_by(func.strftime("%Y-%W", Appointment.appointment_datetime))
        )
        rows = db.execute(stmt).all()
        return jsonify(
            {"series": [{"key": str(k), "dna_rate": float(v or 0)} for k, v in rows]}
        )
    finally:
        db.close()


@dashboard_bp.get("/model/latest")
@require_auth(roles=["admin", "scheduler", "analyst"])
def latest_model(user):
    db = dbsession.SessionLocal()
    try:
        run = (
            db.execute(select(ModelRun).order_by(desc(ModelRun.trained_at)).limit(1))
            .scalar_one_or_none()
        )
        if run is None:
            return jsonify({"model_run": None})
        raw_metrics = json.loads(run.metrics_json)
        return jsonify(
            {
                "model_run": {
                    "model_name": run.model_name,
                    "trained_at": run.trained_at.isoformat(),
                    "metrics": _slim_model_metrics(raw_metrics),
                    "artifact_path": run.artifact_path,
                }
            }
        )
    finally:
        db.close()


@dashboard_bp.get("/reminders")
@require_auth(roles=["admin", "scheduler"])
def reminders(user):
    limit = int(request.args.get("limit", "200"))
    db = dbsession.SessionLocal()
    try:
        stmt = (
            select(ReminderLog, Appointment.appointment_datetime, Appointment.specialty)
            .join(Appointment, Appointment.id == ReminderLog.appointment_id)
            .order_by(desc(ReminderLog.planned_send_at))
            .limit(limit)
        )
        rows = db.execute(stmt).all()
        return jsonify(
            {
                "items": [
                    {
                        "id": r.ReminderLog.id,
                        "appointment_id": r.ReminderLog.appointment_id,
                        "planned_send_at": r.ReminderLog.planned_send_at.isoformat(),
                        "channel": r.ReminderLog.channel,
                        "template": r.ReminderLog.template,
                        "status": r.ReminderLog.status,
                        "notes": r.ReminderLog.notes,
                        "appointment_datetime": r.appointment_datetime.isoformat(),
                        "specialty": r.specialty,
                    }
                    for r in rows
                ]
            }
        )
    finally:
        db.close()


@dashboard_bp.post("/simulations/run")
@require_auth(roles=["admin", "analyst"])
def run_simulation(user):
    """
    Transparent simulation: apply multipliers to predicted DNA probability per risk category.
    """
    body = request.get_json(silent=True) or {}
    multipliers = body.get("multipliers") or {"low": 0.97, "medium": 0.90, "high": 0.80}
    cost_per_dna = float(body.get("cost_per_dna", 165.0))

    db = dbsession.SessionLocal()
    try:
        rows = db.execute(
            select(
                Prediction.risk_category,
                func.avg(Prediction.risk_score),
                func.count(),
            ).group_by(Prediction.risk_category)
        ).all()

        baseline_expected_dnas = 0.0
        adjusted_expected_dnas = 0.0
        breakdown = {}
        for cat, avg_score, n in rows:
            avg_score = float(avg_score or 0.0)
            n = int(n or 0)
            baseline = n * avg_score
            adjusted = baseline * float(multipliers.get(cat, 1.0))
            breakdown[cat] = {
                "count": n,
                "avg_risk": avg_score,
                "baseline_expected_dnas": baseline,
                "adjusted_expected_dnas": adjusted,
            }
            baseline_expected_dnas += baseline
            adjusted_expected_dnas += adjusted

        saved_dnas = max(0.0, baseline_expected_dnas - adjusted_expected_dnas)
        saved_gbp = saved_dnas * cost_per_dna

        return jsonify(
            {
                "baseline_expected_dnas": baseline_expected_dnas,
                "adjusted_expected_dnas": adjusted_expected_dnas,
                "saved_dnas": saved_dnas,
                "saved_gbp": saved_gbp,
                "breakdown": breakdown,
            }
        )
    finally:
        db.close()

