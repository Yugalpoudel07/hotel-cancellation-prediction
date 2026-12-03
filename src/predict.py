"""
Inference helpers shared by the Streamlit app and the Flask API.

One prediction code path for every interface = no "it works in the notebook but
not in the app" surprises.
"""
from __future__ import annotations

import json
from functools import lru_cache

import joblib
import pandas as pd

from src import config
from src.features import INPUT_COLUMNS, segment_features

DEFAULTS = {   # used when an optional field is missing from a request
    "hotel": "City Hotel", "meal": "BB", "country": "PRT", "market_segment": "Online TA",
    "distribution_channel": "TA/TO", "reserved_room_type": "A", "deposit_type": "No Deposit",
    "customer_type": "Transient", "agent": 0, "is_repeated_guest": 0, "previous_cancellations": 0,
    "previous_bookings_not_canceled": 0, "children": 0, "total_of_special_requests": 0,
    "stays_in_weekend_nights": 1, "stays_in_week_nights": 2, "adults": 2, "adr": 100.0,
    "lead_time": 60, "arrival_date_year": 2017, "arrival_date_month": "July", "arrival_date_day_of_month": 15,
}


@lru_cache(maxsize=1)
def load_model():
    """Load the production pipeline and its metadata once (cached)."""
    model = joblib.load(config.FINAL_MODEL_PATH)
    meta = json.loads(config.METADATA_PATH.read_text())
    return model, meta


@lru_cache(maxsize=1)
def load_segmenter():
    return joblib.load(config.SEGMENTER_PATH) if config.SEGMENTER_PATH.exists() else None


def to_frame(bookings) -> pd.DataFrame:
    """Accept a dict, a list of dicts or a DataFrame; fill optional fields; validate."""
    df = pd.DataFrame([bookings]) if isinstance(bookings, dict) else pd.DataFrame(bookings)
    for col in INPUT_COLUMNS:
        df[col] = df[col].fillna(DEFAULTS[col]) if col in df else DEFAULTS[col]
    numeric = ["lead_time", "arrival_date_year", "arrival_date_day_of_month", "stays_in_weekend_nights",
               "stays_in_week_nights", "adults", "children", "is_repeated_guest", "previous_cancellations",
               "previous_bookings_not_canceled", "agent", "adr", "total_of_special_requests"]
    df[numeric] = df[numeric].apply(pd.to_numeric, errors="raise")
    if (df["adults"] + df["children"] <= 0).any():
        raise ValueError("A booking needs at least one guest.")
    if (df["adr"] < 0).any() or (df["lead_time"] < 0).any():
        raise ValueError("adr and lead_time must be non-negative.")
    return df[INPUT_COLUMNS]


def risk_band(p: float) -> str:
    if p < 0.25:
        return "Low"
    if p < 0.50:
        return "Medium"
    if p < 0.75:
        return "High"
    return "Very high"


def recommend(p: float, threshold: float, row: dict) -> list[str]:
    """Translate a probability into concrete hotel actions (simple, transparent rules)."""
    if p < threshold:
        return ["No action needed: treat as a normal booking.",
                "Do not ask for a deposit; avoid friction for a likely-to-arrive guest."]
    actions = ["Flag for the revenue team: likely cancellation."]
    if row["deposit_type"] == "No Deposit":
        actions.append("Offer a small discount in exchange for a non-refundable rate, or request a deposit.")
    if row["lead_time"] > 30:
        actions.append("Send a confirmation / reminder email about 30 days and 7 days before arrival.")
    if row["total_of_special_requests"] == 0:
        actions.append("Engage the guest before arrival (room preferences, transfers): engaged guests cancel less.")
    actions.append("Count this room in the overbooking allowance for the arrival date.")
    return actions


def assign_segment(df: pd.DataFrame) -> list[str | None]:
    seg = load_segmenter()
    if seg is None:
        return [None] * len(df)
    feats = segment_features(df)[seg["features"]]
    return [seg["names"][int(label)] for label in seg["kmeans"].predict(seg["scaler"].transform(feats))]


def predict(bookings, threshold: float | None = None) -> list[dict]:
    """Return probability, decision, risk band, segment and actions for each booking."""
    model, meta = load_model()
    thr = meta["threshold"] if threshold is None else threshold
    df = to_frame(bookings)
    proba = model.predict_proba(df)[:, 1]
    segments = assign_segment(df)
    return [{
        "cancel_probability": round(float(p), 4),
        "will_cancel": bool(p >= thr),
        "risk_band": risk_band(p),
        "threshold": thr,
        "segment": s,
        "recommended_actions": recommend(p, thr, row),
    } for row, p, s in zip(df.to_dict(orient="records"), proba, segments, strict=True)]
