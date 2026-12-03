"""
Plain-language layer for hotel staff.

Front-desk staff think in "how was it booked?" and "arrival / departure date",
not in "market_segment", "lead_time" or "probability 0.53". This module
translates between the two so the Streamlit app never shows model jargon.
The model itself (src/predict.py) is unchanged.
"""
from __future__ import annotations

from datetime import date, timedelta

import pandas as pd

from src import config

# ---------------------------------------------------------------- friendly choices -> model values
HOTELS = {"City hotel": "City Hotel", "Resort hotel": "Resort Hotel"}

# How the booking came in. Each option sets the three channel fields the model uses.
# The agent is the most common one for that channel in the data (agent IDs are anonymised).
BOOKED_THROUGH = {
    "Online travel website (Booking.com, Expedia…)": {"market_segment": "Online TA", "distribution_channel": "TA/TO", "agent": 9},
    "Travel agent / tour operator (offline)": {"market_segment": "Offline TA/TO", "distribution_channel": "TA/TO", "agent": 28},
    "Directly with the hotel (phone, email, walk-in, our website)": {"market_segment": "Direct", "distribution_channel": "Direct", "agent": 0},
    "Company / corporate account": {"market_segment": "Corporate", "distribution_channel": "Corporate", "agent": 0},
    "Group booking": {"market_segment": "Groups", "distribution_channel": "TA/TO", "agent": 0},
}

DEPOSIT = {
    "No deposit": "No Deposit",
    "Refundable deposit": "Refundable",
    "Paid in advance, non-refundable": "Non Refund",
}

MEALS = {"Room only": "SC", "Breakfast included": "BB", "Breakfast + dinner": "HB", "All meals": "FB"}

GUEST_TYPE = {
    "Individual / family": "Transient",
    "Linked to other rooms (e.g. friends booking several rooms)": "Transient-Party",
    "Part of an official group": "Group",
    "Contract / allotment": "Contract",
}

COUNTRIES = {
    "Portugal": "PRT", "United Kingdom": "GBR", "France": "FRA", "Spain": "ESP", "Germany": "DEU",
    "Italy": "ITA", "Ireland": "IRL", "Belgium": "BEL", "Brazil": "BRA", "Netherlands": "NLD",
    "United States": "USA", "Switzerland": "CHE", "Austria": "AUT", "Sweden": "SWE", "China": "CHN",
    "Poland": "POL", "Russia": "RUS", "Norway": "NOR", "Romania": "ROU", "Finland": "FIN", "Israel": "ISR",
    "Denmark": "DNK", "Australia": "AUS", "Angola": "AGO", "Luxembourg": "LUX", "Morocco": "MAR",
    "Turkey": "TUR", "Argentina": "ARG", "Hungary": "HUN", "Japan": "JPN", "India": "IND",
    "Czech Republic": "CZE", "South Korea": "KOR", "Greece": "GRC", "Croatia": "HRV", "Algeria": "DZA",
    "Estonia": "EST", "Iran": "IRN", "Other / not known": "Unknown",
}

# Cautiousness setting for managers (replaces the "decision threshold" slider).
CAUTION = {
    "Catch almost every cancellation (recommended)": 0.17,
    "Balanced": 0.30,
    "Only warn about the riskiest bookings": 0.50,
}


# ---------------------------------------------------------------- dates
def split_nights(arrival: date, departure: date) -> tuple[int, int]:
    """Count weekend nights (Saturday and Sunday nights, as in the dataset) and week nights."""
    nights = [arrival + timedelta(days=i) for i in range((departure - arrival).days)]
    weekend = sum(d.weekday() >= 5 for d in nights)
    return weekend, len(nights) - weekend


def to_booking(*, hotel, booked_on, arrival, departure, adults, children, country, booked_through,
               deposit, price, meal="Breakfast included", requests=0, returning=False, previous_stays=0,
               previous_cancellations=0, guest_type="Individual / family", room_type="A") -> dict:
    """Turn the friendly form answers into the input dict the model expects."""
    weekend, week = split_nights(arrival, departure)
    return {
        "hotel": HOTELS.get(hotel, hotel),
        "lead_time": (arrival - booked_on).days,
        "arrival_date_year": arrival.year,
        "arrival_date_month": config.MONTHS[arrival.month - 1],
        "arrival_date_day_of_month": arrival.day,
        "stays_in_weekend_nights": weekend,
        "stays_in_week_nights": week,
        "adults": int(adults),
        "children": int(children),
        "meal": MEALS.get(meal, meal),
        "country": COUNTRIES.get(country, country),
        **BOOKED_THROUGH[booked_through],
        "is_repeated_guest": int(bool(returning) or previous_stays > 0),
        "previous_cancellations": int(previous_cancellations),
        "previous_bookings_not_canceled": int(previous_stays),
        "reserved_room_type": room_type,
        "deposit_type": DEPOSIT.get(deposit, deposit),
        "customer_type": GUEST_TYPE.get(guest_type, guest_type),
        "adr": float(price),
        "total_of_special_requests": int(requests),
    }


# ---------------------------------------------------------------- results in plain words
def out_of_ten(p: float) -> str:
    n = round(p * 10)
    return "fewer than 1 in 10" if n == 0 else f"about {n} in 10"


def verdict(p: float, threshold: float, deposit_type: str) -> dict:
    """Risk level, colour, one-line message and a to-do list for the front desk."""
    if deposit_type == "Non Refund":
        # In the historical data these were mostly group blocks released by agents, so the model
        # over-rates them. For the hotel the money is already paid, so there is nothing to act on.
        return {"level": "Safe", "emoji": "🟢", "color": "#008a17",
                "message": "Paid in advance and non-refundable: the hotel keeps the money even if the guest cancels.",
                "todo": ["No action needed. Treat as a normal booking."]}
    if p < threshold:
        return {"level": "Low risk", "emoji": "🟢", "color": "#008a17",
                "message": "This guest will very likely arrive.",
                "todo": ["No action needed. Treat as a normal booking.",
                         "Don't ask for a deposit: keep it easy for a guest who is likely to come."]}
    if p < max(0.5, threshold + 0.01):
        return {"level": "Medium risk", "emoji": "🟡", "color": "#d68a00",
                "message": "This booking might be cancelled.",
                "todo": ["Send a friendly confirmation email now.",
                         "Send a reminder 7 days before arrival.",
                         "Ask about their preferences (late check-in, room, airport transfer): guests who make plans tend to come."]}
    todo = []
    if deposit_type == "No Deposit":
        todo.append("Ask for a deposit, or offer a small discount for a non-refundable rate.")
    todo += ["Call or email to confirm the booking about 30 days and 7 days before arrival.",
             "Ask about their preferences (late check-in, room, airport transfer).",
             "Tell the revenue / reservations manager: this room can be counted when overbooking that date."]
    return {"level": "High risk", "emoji": "🔴", "color": "#d93025",
            "message": "This booking is likely to be cancelled.", "todo": todo}


# ---------------------------------------------------------------- simple spreadsheet upload
SHEET_COLUMNS = ["Booking reference", "Hotel", "Date booked", "Arrival date", "Departure date", "Adults", "Children",
                 "Country", "Booked through", "Deposit", "Price per night", "Meal", "Special requests",
                 "Stayed with us before", "Previous cancellations"]

SHEET_HELP = {
    "Booking reference": "Your own booking number (optional, just copied to the result)",
    "Hotel": "City hotel or Resort hotel",
    "Date booked / Arrival date / Departure date": "Dates as YYYY-MM-DD, e.g. 2027-03-15",
    "Country": "Country name (e.g. Germany) or 3-letter code (e.g. DEU)",
    "Booked through": "Online travel website, Travel agent, Direct, Company, or Group",
    "Deposit": "None, Refundable, or Non-refundable",
    "Meal": "Room only, Breakfast, Breakfast + dinner, or All meals",
    "Stayed with us before": "Yes or No",
}

_SHORT_CHANNEL = {"online": 0, "website": 0, "ota": 0, "agent": 1, "tour": 1, "offline": 1, "direct": 2,
                  "phone": 2, "walk": 2, "company": 3, "corporate": 3, "group": 4}
_SHORT_DEPOSIT = {"none": "No Deposit", "non": "Non Refund", "refundable": "Refundable", "no": "No Deposit"}  # order matters
_SHORT_MEAL = {"room": "SC", "none": "SC", "all": "FB", "full": "FB", "dinner": "HB", "half": "HB", "breakfast": "BB"}


def _match(text, table: dict, default):
    t = str(text).strip().lower()
    for key, value in table.items():
        if key in t:
            return value
    return default


def _yes(value) -> bool:
    return str(value).strip().lower() in {"yes", "y", "true", "1"}


def sheet_to_bookings(df: pd.DataFrame) -> list[dict]:
    """Read the simple staff spreadsheet (SHEET_COLUMNS) into model inputs. Raises ValueError with a clear message."""
    missing = [c for c in ["Arrival date", "Departure date"] if c not in df]
    if missing:
        raise ValueError(f"The file is missing these columns: {', '.join(missing)}. Download the example file to see the layout.")
    channels = list(BOOKED_THROUGH)
    codes = {name.lower(): code for name, code in COUNTRIES.items()}
    out = []
    for i, row in df.iterrows():
        try:
            arrival = pd.to_datetime(row["Arrival date"]).date()
            departure = pd.to_datetime(row["Departure date"]).date()
            booked = pd.to_datetime(row.get("Date booked")).date() if pd.notna(row.get("Date booked")) else arrival - timedelta(days=60)
        except (ValueError, TypeError):
            raise ValueError(f"Row {i + 2}: a date could not be read. Use the format YYYY-MM-DD.") from None
        if departure <= arrival:
            raise ValueError(f"Row {i + 2}: departure must be after arrival.")
        if booked > arrival:
            raise ValueError(f"Row {i + 2}: the booking date is after the arrival date.")
        country = str(row.get("Country", "")).strip()
        country = codes.get(country.lower(), country.upper() if len(country) == 3 else "Unknown")
        get = lambda col, default: row[col] if col in row and pd.notna(row[col]) else default  # noqa: E731
        out.append(to_booking(
            hotel="Resort Hotel" if "resort" in str(get("Hotel", "")).lower() else "City Hotel",
            booked_on=booked, arrival=arrival, departure=departure,
            adults=get("Adults", 2), children=get("Children", 0), country=country,
            booked_through=(str(get("Booked through", "")).strip() if str(get("Booked through", "")).strip() in BOOKED_THROUGH
                            else channels[_match(get("Booked through", "online"), _SHORT_CHANNEL, 0)]),
            deposit=_match(get("Deposit", "none"), _SHORT_DEPOSIT, "No Deposit"),
            price=get("Price per night", 100), meal=_match(get("Meal", "breakfast"), _SHORT_MEAL, "BB"),
            requests=get("Special requests", 0), returning=_yes(get("Stayed with us before", "No")),
            previous_cancellations=get("Previous cancellations", 0),
        ))
    return out
