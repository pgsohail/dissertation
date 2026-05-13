from __future__ import annotations

import pandas as pd


FEATURE_COLUMNS = [
    "specialty",
    "age_group",
    "gender",
    "imd_quintile",
    "distance_km",
    "day_of_week",
    "time_of_day_bucket",
    "lead_time_days",
]

LABEL_COLUMN = "dna"  # 1 if DNA, else 0


def appointments_to_frame(rows: list[dict]) -> pd.DataFrame:
    df = pd.DataFrame(rows)
    return df

