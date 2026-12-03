"""
Central configuration for the project.

Keeping paths, column lists and business assumptions in ONE place is an
industry habit: notebooks, the training script, the Streamlit app and the API
all import from here, so a change is made once and stays consistent.
"""
from pathlib import Path

# --------------------------------------------------------------------------
# Paths
# --------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parents[1]
DATA_RAW = ROOT / "data" / "raw" / "hotel_bookings.csv"
DATA_PROCESSED = ROOT / "data" / "processed" / "bookings_clean.csv"
MODELS_DIR = ROOT / "models"
FIGURES_DIR = ROOT / "reports" / "figures"
REPORTS_DIR = ROOT / "reports"

FINAL_MODEL_PATH = MODELS_DIR / "final_model.joblib"         # refit on ALL data (production)
METADATA_PATH = MODELS_DIR / "model_metadata.json"           # threshold + honest test metrics
SEGMENTER_PATH = MODELS_DIR / "segmentation.joblib"          # K-Means booking segments (notebook 06)
BEST_PARAMS_PATH = MODELS_DIR / "best_params.json"           # tuned hyperparameters (src.train --tune)

DATA_URL = (
    "https://raw.githubusercontent.com/rfordatascience/tidytuesday/master/"
    "data/2020/2020-02-11/hotels.csv"
)

RANDOM_STATE = 42

MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]
TARGET = "is_canceled"

# --------------------------------------------------------------------------
# Leakage: columns that are NOT known at the moment a booking is made.
# A model that uses them looks brilliant offline and is useless in production.
# --------------------------------------------------------------------------
LEAKAGE_COLS = [
    "reservation_status",        # literally "Canceled" / "Check-Out" -> the answer itself
    "reservation_status_date",   # date the final status was set (cancellation date)
    "assigned_room_type",        # assigned at check-in; only exists for guests who arrive
    "booking_changes",           # keeps changing until arrival or cancellation
    "required_car_parking_spaces",  # 0% cancellation among 7,300 bookings that have it ->
                                    # almost certainly recorded at arrival (suspected leakage)
]

# Columns dropped for other reasons (documented in notebook 02)
DROP_COLS = [
    "company",                   # ~94% missing -> replaced by the flag `has_company`
    "arrival_date_year",         # a calendar year cannot generalise to future years
    "arrival_date_week_number",  # redundant with month + day
    "arrival_date_day_of_month", # replaced by weekday of arrival
]

# --------------------------------------------------------------------------
# Time-based split (by arrival date). Mimics deployment: learn from the past,
# predict the future.
# --------------------------------------------------------------------------
TRAIN_END = "2016-12-31"   # train:      2015-07-01 .. 2016-12-31
VALID_END = "2017-04-30"   # validation: 2017-01-01 .. 2017-04-30 (threshold tuning)
                           # test:       2017-05-01 .. 2017-08-31 (touched ONCE)

# --------------------------------------------------------------------------
# Business assumptions used to choose the decision threshold.
# Expressed as a fraction of one booking's revenue so they are easy to explain.
# --------------------------------------------------------------------------
COST_FALSE_NEGATIVE = 1.00  # we missed a cancellation -> room likely stays empty
COST_FALSE_POSITIVE = 0.20  # we flagged a loyal guest -> deposit request / call, small goodwill loss
