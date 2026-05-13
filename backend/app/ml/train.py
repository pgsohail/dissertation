from __future__ import annotations

import json
import os
from dataclasses import dataclass

import joblib
import numpy as np
import pandas as pd
from sqlalchemy import select, desc
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    precision_recall_fscore_support,
    roc_auc_score,
    confusion_matrix,
    roc_curve,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.ensemble import RandomForestClassifier

from xgboost import XGBClassifier

import app.db.session as dbsession
from app.db.models import Appointment, ModelRun
from app.ml.features import FEATURE_COLUMNS


def _load_training_df(limit: int = 100000) -> pd.DataFrame:
    db = dbsession.SessionLocal()
    try:
        rows = (
            db.execute(
                select(Appointment)
                .where(Appointment.attended != None)
                .order_by(desc(Appointment.appointment_datetime))
                .limit(limit)
            )
            .scalars()
            .all()
        )
        data = []
        for a in rows:
            data.append(
                {
                    "specialty": a.specialty,
                    "age_group": a.age_group,
                    "gender": a.gender,
                    "imd_quintile": a.imd_quintile,
                    "distance_km": a.distance_km,
                    "day_of_week": a.day_of_week,
                    "time_of_day_bucket": a.time_of_day_bucket,
                    "lead_time_days": a.lead_time_days,
                    "dna": 0 if a.attended else 1,
                }
            )
        return pd.DataFrame(data)
    finally:
        db.close()


def _build_preprocess():
    cat_cols = ["specialty", "age_group", "gender", "time_of_day_bucket"]
    num_cols = ["imd_quintile", "distance_km", "day_of_week", "lead_time_days"]

    categorical = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore")),
        ]
    )
    numeric = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
        ]
    )
    return ColumnTransformer(
        transformers=[
            ("cat", categorical, cat_cols),
            ("num", numeric, num_cols),
        ]
    )


def _evaluate(model, X_test, y_test) -> dict:
    proba = model.predict_proba(X_test)[:, 1]
    pred = (proba >= 0.5).astype(int)
    p, r, f1, _ = precision_recall_fscore_support(y_test, pred, average="binary", zero_division=0)
    auc = roc_auc_score(y_test, proba) if len(np.unique(y_test)) > 1 else None
    cm = confusion_matrix(y_test, pred).tolist()
    roc = None
    if len(np.unique(y_test)) > 1:
        fpr, tpr, thr = roc_curve(y_test, proba)
        # Downsample for UI payload size
        step = max(1, int(len(fpr) / 200))
        roc = {
            "fpr": [float(x) for x in fpr[::step]],
            "tpr": [float(x) for x in tpr[::step]],
            "thresholds": [float(x) for x in thr[::step]],
        }
    return {
        "precision": float(p),
        "recall": float(r),
        "f1": float(f1),
        "roc_auc": float(auc) if auc is not None else None,
        "confusion_matrix": cm,
        "roc_curve": roc,
    }


def train_and_register_best_model(models_dir: str) -> dict:
    os.makedirs(models_dir, exist_ok=True)
    df = _load_training_df()
    if df.empty:
        raise RuntimeError("No training data found in DB.")

    X = df[FEATURE_COLUMNS]
    y = df["dna"].astype(int)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y if y.nunique() > 1 else None
    )

    preprocess = _build_preprocess()

    candidates = [
        ("logreg", LogisticRegression(max_iter=1000, class_weight="balanced")),
        ("rf", RandomForestClassifier(n_estimators=300, random_state=42, class_weight="balanced_subsample")),
        ("xgb", XGBClassifier(
            n_estimators=400,
            max_depth=6,
            learning_rate=0.08,
            subsample=0.9,
            colsample_bytree=0.9,
            reg_lambda=1.0,
            eval_metric="logloss",
            random_state=42,
        )),
    ]

    best = None
    results = {}
    for name, clf in candidates:
        pipe = Pipeline(steps=[("preprocess", preprocess), ("model", clf)])
        pipe.fit(X_train, y_train)
        metrics = _evaluate(pipe, X_test, y_test)
        results[name] = metrics
        score = metrics["f1"]
        if best is None or score > best["score"]:
            best = {"name": name, "score": score, "pipe": pipe, "metrics": metrics}

    artifact_path = os.path.join(models_dir, f"best_model_{best['name']}.joblib")
    joblib.dump(best["pipe"], artifact_path)

    db = dbsession.SessionLocal()
    try:
        run = ModelRun(
            model_name=best["name"],
            metrics_json=json.dumps({"best": best["metrics"], "all": results}),
            artifact_path=artifact_path,
        )
        db.add(run)
        db.commit()
    finally:
        db.close()

    return {"best_model": best["name"], "artifact_path": artifact_path, "metrics": best["metrics"], "all": results}

