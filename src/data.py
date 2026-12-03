"""
Data loading, cleaning and splitting.

Every cleaning rule here is justified in notebooks/02_data_cleaning.ipynb.
The functions are pure (DataFrame in -> DataFrame out) so they are easy to test.
"""
from __future__ import annotations

import urllib.request

import pandas as pd

from src import config


def download_data(force: bool = False) -> None:
    """Download the raw CSV (Antonio, Almeida & Nunes, 2019; CC BY 4.0)."""
    config.DATA_RAW.parent.mkdir(parents=True, exist_ok=True)
    if config.DATA_RAW.exists() and not force:
        print(f"Raw data already present: {config.DATA_RAW}")
        return
    print(f"Downloading {config.DATA_URL} ...")
    urllib.request.urlretrieve(config.DATA_URL, config.DATA_RAW)
    print("Done.")


def load_raw() -> pd.DataFrame:
    """Load the raw bookings file, downloading it first if needed."""
    if not config.DATA_RAW.exists():
        download_data()
    return pd.read_csv(config.DATA_RAW)


def arrival_date(df: pd.DataFrame) -> pd.Series:
    """Real datetime built from the three arrival columns (invalid dates -> NaT)."""
    month_num = df["arrival_date_month"].map({m: i + 1 for i, m in enumerate(config.MONTHS)})
    parts = {"year": df["arrival_date_year"], "month": month_num, "day": df["arrival_date_day_of_month"]}
    return pd.to_datetime(parts, errors="coerce")


def clean(df: pd.DataFrame, drop_duplicates: bool = True, verbose: bool = True) -> pd.DataFrame:
    """
    Apply the cleaning rules. Returns a new DataFrame; the raw data is never modified.

    Rules (see notebook 02 for the evidence behind each one):
      1. Remove exact duplicate rows (no booking ID exists, and duplicates
         would sit in both train and validation folds -> inflated scores).
      2. children: 4 missing -> 0 (the mode; the other guest columns have no NA).
      3. country: missing -> "Unknown";  agent: missing -> 0 (= booked without an agent).
      4. company: 94% missing -> keep only the flag `has_company`.
      5. meal: "Undefined" means "SC" (no meal) according to the dataset paper.
      6. Remove impossible rows: zero guests, negative price, the single 5,400 price,
         and the 2 rows with market_segment "Undefined".
    """
    log = []
    df = df.copy()
    n0 = len(df)

    if drop_duplicates:
        df = df.drop_duplicates()
        log.append(f"exact duplicates removed: {n0 - len(df):,}")

    df["children"] = df["children"].fillna(0).astype(int)
    df["country"] = df["country"].fillna("Unknown")
    df["agent"] = df["agent"].fillna(0).astype(int)
    df["has_company"] = df["company"].notna().astype(int)
    df["meal"] = df["meal"].replace("Undefined", "SC")

    before = len(df)
    guests = df["adults"] + df["children"] + df["babies"]
    df = df[guests > 0]
    log.append(f"zero-guest bookings removed: {before - len(df):,}")

    before = len(df)
    df = df[(df["adr"] >= 0) & (df["adr"] < 1000)]
    log.append(f"price outliers removed (adr < 0 or >= 1000): {before - len(df):,}")

    before = len(df)
    df = df[(df["market_segment"] != "Undefined") & (df["distribution_channel"] != "Undefined")]
    log.append(f"'Undefined' segment/channel rows removed: {before - len(df):,}")

    df["arrival_date"] = arrival_date(df)
    df = df.sort_values("arrival_date").reset_index(drop=True)

    if verbose:
        print("\n".join(" - " + line for line in log))
        print(f" = rows: {n0:,} -> {len(df):,}  ({len(df) / n0:.1%} kept)")
    return df


def time_split(df: pd.DataFrame):
    """Split by arrival date into train / validation / test (past -> future)."""
    train = df[df["arrival_date"] <= config.TRAIN_END]
    valid = df[(df["arrival_date"] > config.TRAIN_END) & (df["arrival_date"] <= config.VALID_END)]
    test = df[df["arrival_date"] > config.VALID_END]
    return train, valid, test


def xy(df: pd.DataFrame):
    """Separate features and target, dropping leakage columns."""
    X = df.drop(columns=[config.TARGET] + [c for c in config.LEAKAGE_COLS if c in df.columns])
    y = df[config.TARGET].astype(int)
    return X, y


if __name__ == "__main__":
    download_data()
    raw = load_raw()
    cleaned = clean(raw)
    config.DATA_PROCESSED.parent.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(config.DATA_PROCESSED, index=False)
    print(f"Saved {config.DATA_PROCESSED}")
    tr, va, te = time_split(cleaned)
    for name, part in [("train", tr), ("valid", va), ("test", te)]:
        print(f"{name:5s} {len(part):6,} rows  cancel rate {part[config.TARGET].mean():.1%}")
