"""
Feature engineering + preprocessing, packaged as scikit-learn objects.

Why a Pipeline instead of transforming the DataFrame by hand?
  * The SAME code runs in training, in cross-validation, in the Streamlit app
    and in the API -> no "training/serving skew".
  * Anything that LEARNS from data (scaler means, one-hot categories, rare-level
    grouping) is fitted on the training fold only -> no leakage into validation.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.data import arrival_date

# Raw input columns the model expects (what a hotel system knows at booking time)
INPUT_COLUMNS = [
    "hotel", "lead_time", "arrival_date_month", "arrival_date_day_of_month",
    "arrival_date_year", "stays_in_weekend_nights", "stays_in_week_nights",
    "adults", "children", "meal", "country", "market_segment", "distribution_channel",
    "is_repeated_guest", "previous_cancellations", "previous_bookings_not_canceled",
    "reserved_room_type", "deposit_type", "agent", "customer_type", "adr",
    "total_of_special_requests",
]

# Final feature set after selection (notebook 04). Removed because they added nothing in
# permutation importance AND cross-validation showed no loss without them:
#   babies, has_company, days_in_waiting_list, total_guests, adr_per_person,
#   stays_in_week_nights, stays_in_weekend_nights (redundant with total_nights + weekend_share)
DROPPED_BY_SELECTION = ["babies", "has_company", "days_in_waiting_list", "total_guests",
                        "adr_per_person", "stays_in_week_nights", "stays_in_weekend_nights"]

ALL_NUMERIC_CANDIDATES = [
    "lead_time_log", "stays_in_weekend_nights", "stays_in_week_nights", "total_nights",
    "adults", "children", "babies", "total_guests", "adr_log", "adr_per_person",
    "is_repeated_guest", "previous_cancellations", "previous_bookings_not_canceled",
    "prev_cancel_ratio", "days_in_waiting_list", "total_of_special_requests",
    "has_company", "has_agent", "weekend_share", "arrival_weekday", "booking_month",
]
NUMERIC_FEATURES = [c for c in ALL_NUMERIC_CANDIDATES if c not in DROPPED_BY_SELECTION]

CATEGORICAL_FEATURES = [
    "hotel", "arrival_date_month", "meal", "country", "market_segment",
    "distribution_channel", "reserved_room_type", "deposit_type",
    "customer_type", "agent",
]


class BookingFeatureEngineer(BaseEstimator, TransformerMixin):
    """
    Create business-meaningful features from raw booking columns.

    Stateless (learns nothing from data), so it is safe to apply before the split,
    but we keep it inside the Pipeline so the app can send raw inputs.
    """

    def fit(self, X, y=None):
        return self

    def __init__(self, keep_all: bool = False):
        self.keep_all = keep_all   # True -> return every candidate feature (used for selection analysis)

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        X = X.copy()
        for col, default in [("babies", 0), ("has_company", 0), ("days_in_waiting_list", 0)]:
            if col not in X:          # optional inputs: the app does not need to send them
                X[col] = default
        X["children"] = X["children"].fillna(0)
        X["total_nights"] = X["stays_in_weekend_nights"] + X["stays_in_week_nights"]
        X["total_guests"] = X["adults"] + X["children"] + X["babies"].fillna(0)
        # Share of the stay that falls on a weekend (leisure vs business trip signal)
        X["weekend_share"] = np.where(X["total_nights"] > 0,
                                      X["stays_in_weekend_nights"] / X["total_nights"].clip(lower=1), 0)
        # Price per guest; adults count fully, children half (a common revenue-management convention)
        X["adr_per_person"] = X["adr"] / (X["adults"] + 0.5 * X["children"]).clip(lower=1)
        # Log transforms tame heavy right skew (helps linear models / KNN; trees don't care)
        X["lead_time_log"] = np.log1p(X["lead_time"].clip(lower=0))
        X["adr_log"] = np.log1p(X["adr"].clip(lower=0))
        # Customer history: what share of this guest's past bookings were cancelled?
        past = X["previous_cancellations"] + X["previous_bookings_not_canceled"]
        X["prev_cancel_ratio"] = np.where(past > 0, X["previous_cancellations"] / past.clip(lower=1), 0)
        X["agent"] = X["agent"].fillna(0).astype(int)
        X["has_agent"] = (X["agent"] != 0).astype(int)
        X["agent"] = X["agent"].astype(str)
        # Calendar features derived from the arrival date
        arrival = arrival_date(X)
        X["arrival_weekday"] = arrival.dt.weekday.fillna(0)          # 0 = Monday
        booking_date = arrival - pd.to_timedelta(X["lead_time"], unit="D")
        X["booking_month"] = booking_date.dt.month.fillna(0)          # when the booking was made
        cols = ALL_NUMERIC_CANDIDATES if self.keep_all else NUMERIC_FEATURES
        return X[cols + CATEGORICAL_FEATURES]

    def get_feature_names_out(self, input_features=None):
        cols = ALL_NUMERIC_CANDIDATES if self.keep_all else NUMERIC_FEATURES
        return np.array(cols + CATEGORICAL_FEATURES)


def segment_features(df: pd.DataFrame) -> pd.DataFrame:
    """Behavioural features used for K-Means booking segmentation (notebook 06 and the app)."""
    nights = df["stays_in_weekend_nights"] + df["stays_in_week_nights"]
    kids = df["children"].fillna(0) + df.get("babies", 0)
    return pd.DataFrame({
        "lead_time_log": np.log1p(df["lead_time"]),
        "total_nights": nights,
        "weekend_share": df["stays_in_weekend_nights"] / nights.clip(lower=1),
        "adults": df["adults"],
        "has_children": (kids > 0).astype(int),
        "adr_log": np.log1p(df["adr"]),
        "special_requests": df["total_of_special_requests"],
        "is_repeated_guest": df["is_repeated_guest"],
        "via_online_ta": (df["market_segment"] == "Online TA").astype(int),
    })


def build_preprocessor(numeric=None, categorical=None, min_frequency: int = 100) -> ColumnTransformer:
    """
    Scale numeric columns and one-hot encode categoricals.

    `min_frequency` groups rare countries/agents into an 'infrequent' bucket, which
    prevents hundreds of near-empty columns and handles unseen categories in production.
    """
    numeric = NUMERIC_FEATURES if numeric is None else numeric
    categorical = CATEGORICAL_FEATURES if categorical is None else categorical
    num_pipe = Pipeline([("impute", SimpleImputer(strategy="median")),
                         ("scale", StandardScaler())])
    cat_pipe = Pipeline([("impute", SimpleImputer(strategy="most_frequent")),
                         ("onehot", OneHotEncoder(handle_unknown="infrequent_if_exist",
                                                  min_frequency=min_frequency,
                                                  sparse_output=False))])
    return ColumnTransformer([("num", num_pipe, numeric),
                              ("cat", cat_pipe, categorical)],
                             verbose_feature_names_out=False)


def make_pipeline(model, numeric=None, categorical=None) -> Pipeline:
    """Full pipeline: raw booking columns -> engineered features -> encoded matrix -> model."""
    return Pipeline([
        ("features", BookingFeatureEngineer()),
        ("preprocess", build_preprocessor(numeric, categorical)),
        ("model", model),
    ])
