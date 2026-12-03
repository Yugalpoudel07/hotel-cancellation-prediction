"""
Booking Check: a simple cancellation-risk tool for hotel staff (Streamlit).

Written for receptionists and managers: no machine-learning terms on screen.
Technical details are kept in collapsed "for technical staff" sections.

Run from the project root:
    streamlit run app/streamlit_app.py
"""
import sys
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src import config  # noqa: E402
from src import plain as T  # noqa: E402
from src import predict as P  # noqa: E402

EXAMPLE_SHEET = ROOT / "app" / "example_bookings.csv"

st.set_page_config(page_title="Booking Check", page_icon="🏨", layout="wide")


@st.cache_resource
def get_model():
    return P.load_model()


try:
    model, meta = get_model()
except FileNotFoundError:
    st.error("The prediction files are missing. Ask your technical contact to run `python -m src.train`.")
    st.stop()

AVERAGE = meta["base_cancel_rate"]

# ---------------------------------------------------------------- sidebar
st.sidebar.title("🏨 Booking Check")
st.sidebar.caption("Find out which bookings may cancel, and what to do about it.")
page = st.sidebar.radio("Menu", ["Check one booking", "Check a list of bookings", "Tips for the team", "How reliable is it?"],
                        label_visibility="collapsed")
st.sidebar.divider()
with st.sidebar.expander("⚙️ Manager setting"):
    caution = st.radio("How many warnings do you want?", list(T.CAUTION), index=0,
                       help="More warnings = fewer surprises (empty rooms), but staff will contact some guests who would have come anyway.")
threshold = T.CAUTION[caution]


def result_card(v: dict, p: float):
    """Big coloured box with the verdict, readable at a glance."""
    chance = "" if v["level"] == "Safe" else (
        f"<div style='font-size:1.05rem;margin-top:.4rem'>Bookings like this one: <b>{T.out_of_ten(p)}</b> get cancelled "
        f"(for a typical booking it's about {round(AVERAGE * 10)} in 10).</div>")
    st.markdown(
        f"<div style='border-left:10px solid {v['color']};background:{v['color']}14;padding:1rem 1.3rem;border-radius:8px'>"
        f"<div style='font-size:2rem;font-weight:800;color:{v['color']}'>{v['emoji']} {v['level']}</div>"
        f"<div style='font-size:1.2rem;margin-top:.2rem'>{v['message']}</div>{chance}</div>",
        unsafe_allow_html=True)


def ways_to_lower(booking: dict, p: float) -> list[str]:
    """Only suggest things staff can actually do, and only if they lower the risk."""
    ideas = {
        "Ask the guest about special wishes (late check-in, high floor, extra bed, airport pick-up) and note them":
            {"total_of_special_requests": min(booking["total_of_special_requests"] + 1, 5)},
        "Offer a 10% discount on the room price": {"adr": booking["adr"] * 0.9},
    }
    results = P.predict([{**booking, **change} for change in ideas.values()], threshold)
    out = []
    for text, r in zip(ideas, results, strict=True):
        drop = (p - r["cancel_probability"]) * 100
        if drop >= 1:
            out.append(f"{text}: lowers the risk by about {drop:.0f} in 100.")
    return out


# ================================================================ page 1: one booking
if page == "Check one booking":
    st.title("Check one booking")
    st.write("Fill in what you know about the booking and press **Check this booking**.")

    with st.form("booking"):
        c1, c2, c3 = st.columns(3)
        today = date.today()
        with c1:
            st.markdown("#### 📅 Dates")
            hotel = st.radio("Hotel", list(T.HOTELS), horizontal=True)
            booked_on = st.date_input("Date the booking was made", today)
            arrival = st.date_input("Arrival date", today + timedelta(days=45))
            departure = st.date_input("Departure date", today + timedelta(days=48))
        with c2:
            st.markdown("#### 👪 Guests")
            adults = st.number_input("Adults", 0, 10, 2)
            children = st.number_input("Children and babies", 0, 10, 0)
            country = st.selectbox("Guest's country", list(T.COUNTRIES), index=list(T.COUNTRIES).index("United Kingdom"))
            stayed_before = st.number_input("Times this guest has stayed with us before", 0, 80, 0)
            cancelled_before = st.number_input("Times this guest has cancelled with us before", 0, 30, 0)
        with c3:
            st.markdown("#### 💳 Booking")
            booked_through = st.selectbox("How was it booked?", list(T.BOOKED_THROUGH))
            deposit = st.selectbox("Deposit", list(T.DEPOSIT))
            price = st.number_input("Room price per night", 0.0, 2000.0, 110.0, 5.0)
            meal = st.selectbox("Meals", list(T.MEALS), index=1)
            requests = st.number_input("Special wishes from the guest", 0, 5, 0,
                                       help="e.g. late check-in, high floor, extra bed, cot, airport transfer")
        with st.expander("More details (optional)"):
            guest_type = st.selectbox("Type of booking", list(T.GUEST_TYPE))
        submitted = st.form_submit_button("🔍 Check this booking", type="primary", width="stretch")

    if submitted:
        problems = []
        if arrival < booked_on:
            problems.append("The arrival date is before the date the booking was made.")
        if departure <= arrival:
            problems.append("The departure date must be after the arrival date.")
        if adults + children == 0:
            problems.append("Please enter at least one guest.")
        for msg in problems:
            st.error(msg)
        if not problems:
            booking = T.to_booking(hotel=hotel, booked_on=booked_on, arrival=arrival, departure=departure, adults=adults,
                                   children=children, country=country, booked_through=booked_through, deposit=deposit,
                                   price=price, meal=meal, requests=requests, previous_stays=stayed_before,
                                   previous_cancellations=cancelled_before, guest_type=guest_type)
            p = P.predict(booking, threshold)[0]["cancel_probability"]
            v = T.verdict(p, threshold, booking["deposit_type"])
            st.divider()
            result_card(v, p)
            left, right = st.columns(2)
            with left:
                st.subheader("✅ What to do")
                st.markdown("\n".join(f"{i}. {item}" for i, item in enumerate(v["todo"], 1)))
            with right:
                if v["level"] in ("Medium risk", "High risk"):
                    st.subheader("💡 Ways to lower the risk")
                    ideas = ways_to_lower(booking, p)
                    for idea in ideas or ["Follow the steps on the left: a personal contact before arrival is the best you can do."]:
                        st.markdown(f"- {idea}")
            nights = (departure - arrival).days
            st.caption(f"Booked {booking['lead_time']} days before arrival · {nights} night{'s' if nights != 1 else ''}.")

# ================================================================ page 2: a list of bookings
elif page == "Check a list of bookings":
    st.title("Check a list of bookings")
    st.write("Check many bookings at once, for example everyone arriving next month.")
    st.markdown("""
1. **Download the example file** below and open it in Excel.
2. Replace the example rows with your own bookings (one row per booking). Keep the column titles.
3. Save it as **CSV** (in Excel: *File → Save As → CSV*) and drop it in the box below.
""")
    st.caption("🔒 Don't put guest names, emails or phone numbers in the file: the app doesn't need them, and it doesn't save your file.")
    if EXAMPLE_SHEET.exists():
        st.download_button("⬇️ Download the example file", EXAMPLE_SHEET.read_bytes(), "bookings_to_check.csv", "text/csv")
    with st.expander("What to write in each column"):
        st.table(pd.DataFrame({"Column": list(T.SHEET_HELP), "What to write": list(T.SHEET_HELP.values())}))

    up = st.file_uploader("Drop your bookings file here", type="csv")
    if up is not None:
        df = pd.read_csv(up)
        try:
            if "lead_time" in df.columns:          # also accept the technical format used by the API
                bookings = df.to_dict(orient="records")
            else:
                bookings = T.sheet_to_bookings(df)
            res = P.predict(bookings, threshold)
        except Exception as exc:  # show a readable message instead of a crash
            st.error(f"We could not read this file. {exc}")
            st.stop()

        rows = []
        for b, r in zip(bookings, res, strict=True):
            deposit = b.get("deposit_type", "No Deposit")
            v = T.verdict(r["cancel_probability"], threshold, deposit)
            rows.append({"Risk": f"{v['emoji']} {v['level']}", "Chance of cancelling": T.out_of_ten(r["cancel_probability"]),
                         "What to do": v["todo"][0], "_p": r["cancel_probability"] if v["level"] != "Safe" else 0.0})
        out = pd.concat([df.reset_index(drop=True), pd.DataFrame(rows)], axis=1).sort_values("_p", ascending=False)

        high = out["Risk"].str.contains("High").sum()
        med = out["Risk"].str.contains("Medium").sum()
        c1, c2, c3 = st.columns(3)
        c1.metric("Bookings checked", len(out))
        c2.metric("🔴 High risk", int(high))
        c3.metric("🟡 Medium risk", int(med))
        if high + med:
            n = int(high + med)
            st.info(f"Start with the {n} booking{'s' if n != 1 else ''} at the top of the list: contact {'those guests' if n != 1 else 'that guest'} first.")
        else:
            st.success("No risky bookings in this list. 🎉")

        first = [c for c in ["Risk", "Chance of cancelling", "What to do"] if c in out]
        shown = out[first + [c for c in out.columns if c not in first and c != "_p"]]
        st.dataframe(shown, hide_index=True, width="stretch", height=min(36 * (len(shown) + 1) + 3, 700))
        st.download_button("⬇️ Download the checked list (opens in Excel)", shown.to_csv(index=False).encode("utf-8-sig"),
                           "checked_bookings.csv", "text/csv")

# ================================================================ page 3: tips
elif page == "Tips for the team":
    st.title("Tips for the team")
    st.write("What 87,000 past bookings tell us about who cancels, and what staff can do about it.")
    tips = [
        ("📅", "Bookings made far in advance cancel most.",
         "Booked less than a week before arrival: fewer than 1 in 10 cancel. Booked 6–12 months ahead: about 4 in 10. "
         "Keep in touch with early bookers: a confirmation, then a reminder.", "03_lead_time.png"),
        ("🌐", "Online travel websites bring the most cancellations.",
         "About 1 in 3 online-travel-website bookings are cancelled, versus about 1 in 8 for direct and company bookings. "
         "Encourage guests to book directly next time.", "03_deposit_segment.png"),
        ("💬", "Guests who make plans, come.",
         "Guests with no special wishes cancel 1 in 3 times; with 3 or more wishes, fewer than 1 in 5. "
         "Asking about late check-in, room preferences or transfers is a cheap way to keep a booking.", "03_engagement.png"),
        ("🔁", "Returning guests are loyal; past cancellers are not.",
         "Returning guests cancel less than 1 in 10 times. Guests who cancelled before cancel again about 7 in 10 times: "
         "ask them for a deposit.", None),
        ("☀️", "Summer is the riskiest season.",
         "Prices and cancellations are both highest in summer, especially at the resort. Watch summer bookings closely.",
         "03_seasonality.png"),
    ]
    for icon, title, text, fig in tips:
        st.markdown(f"### {icon} {title}")
        st.write(text)
        if fig and (config.FIGURES_DIR / fig).exists():
            with st.expander("See the chart"):
                st.image(str(config.FIGURES_DIR / fig), width="stretch")

# ================================================================ page 4: reliability
else:
    tm = meta["test_metrics"]
    st.title("How reliable is it?")
    st.write("We tested the tool on 4 months of real bookings that it had never seen before.")
    c1, c2, c3 = st.columns(3)
    c1.metric("Cancellations it warned about", f"{tm['recall'] * 100:.0f} out of 100")
    c2.metric("Warnings that really cancelled", f"{tm['precision'] * 100:.0f} out of 100")
    c3.metric("Less money lost to cancellations", f"{1 - tm['cost_per_booking'] / tm['cost_no_model']:.0%}")
    st.markdown(f"""
**What this means for you**

* It **catches almost every cancellation** before it happens, so you can act in time.
* About **half of the warnings are "false alarms"**: the guest would have come anyway. That's on purpose.
  A friendly reminder email costs almost nothing, but an empty room costs a full night's revenue.
  If staff feel there are too many warnings, a manager can change this in **⚙️ Manager setting** in the menu.
* Used this way, the hotel would have lost about **{1 - tm['cost_per_booking'] / tm['cost_no_model']:.0%} less money** to cancellations.

**Good to know**

* The tool learned from past bookings at two hotels in Portugal (2015–2017). Before relying on it at your hotel,
  it should be re-trained on your own booking history.
* It gives a warning, not a certainty. Always be polite: a guest flagged as "high risk" is still a guest.
* Some last-minute cancellations (illness, travel problems) cannot be predicted by anyone.
""")
    with st.expander("For technical staff"):
        st.markdown(f"""
* **Model:** {meta['model_name']}, chosen from 7 algorithms with time-series cross-validation, then tuned.
* **Test period (May–Aug 2017):** ROC-AUC {tm['roc_auc']:.3f} · PR-AUC {tm['pr_auc']:.3f} · recall {tm['recall']:.0%} · precision {tm['precision']:.0%}.
* **Data:** {meta['n_train_rows_final']:,} unique bookings ({meta['data_period'][0]} → {meta['data_period'][1]}),
  *Hotel booking demand datasets*, Antonio, Almeida & Nunes (2019), CC BY 4.0. Production model refit on all data.
* **Warning levels:** "Catch almost every cancellation" = probability threshold {meta['threshold']:.2f}, which minimises expected cost
  (missed cancellation = {meta['cost_false_negative']}, false alarm = {meta['cost_false_positive']} booking revenues).
  High risk = probability ≥ 0.50.
* **Non-refundable deposits** are shown as "Safe" without using the model: in the data they mostly were group blocks
  released by agents (95% cancelled), and the hotel keeps the money anyway.
* **No leakage:** reservation status, assigned room, booking changes and parking requests are excluded.
* Trained {meta['trained_at'][:10]}. REST API: `python api/app.py`.
""")
        if (config.FIGURES_DIR / "05_test_evaluation.png").exists():
            st.image(str(config.FIGURES_DIR / "05_test_evaluation.png"), width="stretch")
