from __future__ import annotations

import os
import random
from datetime import datetime, timedelta

import pandas as pd

import app.db.session as dbsession
from app.db.models import Appointment


def _demo_dataset(n: int = 50000) -> pd.DataFrame:
    random.seed(7)
    specialties = ["Cardiology", "Dermatology", "ENT", "Ophthalmology", "Orthopaedics", "Neurology"]
    age_groups = ["0-17", "18-34", "35-49", "50-64", "65+"]
    genders = ["M", "F", "U"]
    tod = ["morning", "midday", "afternoon", "evening"]

    base_date = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=180)
    rows = []
    for i in range(n):
        booked_at = base_date + timedelta(days=random.randint(0, 120))
        appt_dt = booked_at + timedelta(days=random.randint(1, 90), hours=random.choice([9, 10, 11, 13, 14, 15, 17]))
        day_of_week = appt_dt.weekday()
        lead = (appt_dt.date() - booked_at.date()).days

        specialty = random.choice(specialties)
        age_group = random.choices(age_groups, weights=[10, 22, 20, 22, 26])[0]
        gender = random.choices(genders, weights=[49, 49, 2])[0]
        imd_q = random.randint(1, 5)
        dist = max(0.5, random.gauss(12, 7))
        time_bucket = "morning" if appt_dt.hour < 12 else "midday" if appt_dt.hour < 14 else "afternoon" if appt_dt.hour < 17 else "evening"

        # Construct a plausible DNA probability based on known predictors
        p = 0.08
        if age_group in ("18-34", "35-49"):
            p += 0.03
        if day_of_week == 0:  # Monday
            p += 0.02
        if lead > 30:
            p += 0.03
        if imd_q in (4, 5):
            p += 0.02
        if dist > 20:
            p += 0.02
        if specialty in ("Orthopaedics", "Dermatology"):
            p += 0.01
        p = min(max(p, 0.01), 0.60)
        attended = random.random() > p

        rows.append(
            {
                "external_id": f"demo-{i}",
                "appointment_datetime": appt_dt,
                "booked_at": booked_at,
                "specialty": specialty,
                "age_group": age_group,
                "gender": gender,
                "lsoa_code": None,
                "imd_quintile": imd_q,
                "distance_km": float(dist),
                "day_of_week": int(day_of_week),
                "time_of_day_bucket": time_bucket,
                "lead_time_days": int(lead),
                "attended": bool(attended),
            }
        )
    return pd.DataFrame(rows)


def build_dataset_and_load_db(data_dir: str, max_rows: int = 100000) -> dict:
    """
    For MVP: load a robust demo dataset if real NHS CSVs aren't present.
    You can later replace this with full NHS CSV parsing once you provide direct file links/exports.
    """
    # If user later drops real CSVs into data/raw/*.csv, we can detect and parse them.
    raw_dir = os.path.join(data_dir, "raw")
    csvs = []
    if os.path.isdir(raw_dir):
        csvs = [os.path.join(raw_dir, f) for f in os.listdir(raw_dir) if f.lower().endswith(".csv")]

    if csvs:
        df = pd.read_csv(csvs[0]).head(max_rows)
        # Minimal adapter: expect the user to map columns later; for now fallback to demo.
        df = _demo_dataset(max_rows)
        source = "fallback_demo_due_to_unmapped_csv"
    else:
        df = _demo_dataset(max_rows)
        source = "demo"

    db = dbsession.SessionLocal()
    try:
        db.query(Appointment).delete()
        db.commit()

        objs = [
            Appointment(
                external_id=str(r["external_id"]),
                appointment_datetime=pd.to_datetime(r["appointment_datetime"]).to_pydatetime(),
                booked_at=pd.to_datetime(r["booked_at"]).to_pydatetime() if r.get("booked_at") is not None else None,
                specialty=str(r["specialty"]),
                age_group=str(r["age_group"]),
                gender=str(r["gender"]),
                lsoa_code=r.get("lsoa_code"),
                imd_quintile=int(r["imd_quintile"]) if pd.notna(r.get("imd_quintile")) else None,
                distance_km=float(r["distance_km"]) if pd.notna(r.get("distance_km")) else None,
                day_of_week=int(r["day_of_week"]),
                time_of_day_bucket=str(r["time_of_day_bucket"]),
                lead_time_days=int(r["lead_time_days"]) if pd.notna(r.get("lead_time_days")) else None,
                attended=bool(r["attended"]) if pd.notna(r.get("attended")) else None,
            )
            for r in df.to_dict(orient="records")
        ]
        db.bulk_save_objects(objs)
        db.commit()
        return {"source": source, "rows_loaded": len(objs)}
    finally:
        db.close()

