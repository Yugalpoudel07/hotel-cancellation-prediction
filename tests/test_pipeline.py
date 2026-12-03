"""Sanity tests. Run with:  pytest -q"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src import config, data, features  # noqa: E402

RAW_ROW = {
    "hotel": "City Hotel", "is_canceled": 0, "lead_time": 50, "arrival_date_year": 2016,
    "arrival_date_month": "July", "arrival_date_week_number": 28, "arrival_date_day_of_month": 10,
    "stays_in_weekend_nights": 1, "stays_in_week_nights": 2, "adults": 2, "children": np.nan,
    "babies": 0, "meal": "Undefined", "country": np.nan, "market_segment": "Online TA",
    "distribution_channel": "TA/TO", "is_repeated_guest": 0, "previous_cancellations": 0,
    "previous_bookings_not_canceled": 0, "reserved_room_type": "A", "assigned_room_type": "A",
    "booking_changes": 0, "deposit_type": "No Deposit", "agent": np.nan, "company": np.nan,
    "days_in_waiting_list": 0, "customer_type": "Transient", "adr": 100.0,
    "required_car_parking_spaces": 0, "total_of_special_requests": 1,
    "reservation_status": "Check-Out", "reservation_status_date": "2016-07-13",
}


def make_raw():
    rows = [dict(RAW_ROW), dict(RAW_ROW),                    # an exact duplicate
            {**RAW_ROW, "adults": 0, "children": 0},         # zero guests -> removed
            {**RAW_ROW, "adr": -5.0, "lead_time": 1},        # negative price -> removed
            {**RAW_ROW, "lead_time": 200, "is_canceled": 1}]
    return pd.DataFrame(rows)


def test_clean_rules():
    out = data.clean(make_raw(), verbose=False)
    assert len(out) == 2                                     # duplicate, zero-guest and negative-price rows gone
    assert out["children"].isna().sum() == 0
    assert (out["country"] == "Unknown").all()
    assert (out["agent"] == 0).all()
    assert (out["meal"] == "SC").all()


def test_leakage_columns_removed():
    X, _ = data.xy(data.clean(make_raw(), verbose=False))
    for col in config.LEAKAGE_COLS:
        assert col not in X.columns


def test_feature_engineering_shape_and_values():
    X, _ = data.xy(data.clean(make_raw(), verbose=False))
    E = features.BookingFeatureEngineer().transform(X)
    assert list(E.columns) == features.NUMERIC_FEATURES + features.CATEGORICAL_FEATURES
    assert E[features.NUMERIC_FEATURES].isna().sum().sum() == 0
    assert (E["total_nights"] == 3).all()


def test_time_split_is_chronological():
    df = pd.read_csv(config.DATA_PROCESSED, parse_dates=["arrival_date"]) if config.DATA_PROCESSED.exists() else None
    if df is None:
        pytest.skip("processed data not available")
    tr, va, te = data.time_split(df)
    assert tr["arrival_date"].max() < va["arrival_date"].min() <= va["arrival_date"].max() < te["arrival_date"].min()
    assert len(tr) + len(va) + len(te) == len(df)


@pytest.mark.skipif(not config.FINAL_MODEL_PATH.exists(), reason="model not trained yet")
def test_prediction_and_api():
    from src import predict as P
    res = P.predict({"lead_time": 300, "market_segment": "Online TA"})[0]
    assert 0 <= res["cancel_probability"] <= 1
    low = P.predict({"lead_time": 0, "total_of_special_requests": 3, "market_segment": "Direct",
                     "distribution_channel": "Direct", "is_repeated_guest": 1})[0]
    assert low["cancel_probability"] < res["cancel_probability"]   # model behaves sensibly

    sys.path.insert(0, str(config.ROOT / "api"))
    from app import app
    client = app.test_client()
    assert client.get("/health").json["status"] == "ok"
    assert "/predict" in str(client.get("/").json["endpoints"])
    r = client.post("/predict", json=[{"lead_time": 10}, {"lead_time": 400}])
    assert r.status_code == 200 and len(r.json) == 2
    assert client.post("/predict", json={"adults": 0, "children": 0}).status_code == 422


def test_plain_language_layer():
    from datetime import date

    from src import plain
    # Fri 2027-01-01 -> Mon 2027-01-04: Fri, Sat, Sun nights; dataset counts Sat + Sun nights as weekend
    assert plain.split_nights(date(2027, 1, 1), date(2027, 1, 4)) == (2, 1)
    b = plain.to_booking(hotel="City hotel", booked_on=date(2027, 1, 1), arrival=date(2027, 3, 1), departure=date(2027, 3, 3),
                         adults=2, children=0, country="Germany", booked_through=list(plain.BOOKED_THROUGH)[2],
                         deposit="No deposit", price=90)
    assert b["lead_time"] == 59 and b["country"] == "DEU" and b["market_segment"] == "Direct" and b["meal"] == "BB"
    assert plain.verdict(0.9, 0.17, "Non Refund")["level"] == "Safe"
    assert plain.verdict(0.05, 0.17, "No Deposit")["level"] == "Low risk"
    assert plain.verdict(0.30, 0.17, "No Deposit")["level"] == "Medium risk"
    assert plain.verdict(0.80, 0.17, "No Deposit")["level"] == "High risk"
    assert plain.out_of_ten(0.62) == "about 6 in 10"


def test_staff_spreadsheet():
    from src import plain
    sheet = pd.DataFrame([{"Arrival date": "2027-05-01", "Departure date": "2027-05-03", "Date booked": "2027-04-01",
                           "Booked through": "Directly with the hotel (phone, email, walk-in, our website)", "Deposit": "None",
                           "Meal": "Breakfast + dinner", "Country": "fra"},
                          {"Arrival date": "2027-05-01", "Departure date": "2027-05-02", "Booked through": "Travel agent",
                           "Deposit": "Non-refundable", "Country": "Japan"}])
    b = plain.sheet_to_bookings(sheet)
    assert b[0]["market_segment"] == "Direct" and b[0]["deposit_type"] == "No Deposit" and b[0]["meal"] == "HB"
    assert b[0]["country"] == "FRA" and b[0]["lead_time"] == 30
    assert b[1]["market_segment"] == "Offline TA/TO" and b[1]["deposit_type"] == "Non Refund" and b[1]["country"] == "JPN"
    with pytest.raises(ValueError):
        plain.sheet_to_bookings(pd.DataFrame([{"Arrival date": "2027-05-03", "Departure date": "2027-05-01"}]))
    example = config.ROOT / "app" / "example_bookings.csv"
    if example.exists():
        assert len(plain.sheet_to_bookings(pd.read_csv(example))) > 5
