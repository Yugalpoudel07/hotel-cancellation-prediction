# 🏨 Booking Check: Hotel Booking Cancellation Prediction

**A simple tool for hotel staff that warns which bookings are likely to be cancelled, and tells the front desk what to do about it,
so fewer rooms end up empty.**

No technical knowledge is needed to use it: you type in a booking the way you would in your reservation system,
and you get a clear answer in plain words: 🟢 Low risk, 🟡 Medium risk or 🔴 High risk, plus a short to-do list.

### 👉 [Open Booking Check online](https://hotel-cancellation-prediction-yugal-poudel.streamlit.app/): nothing to install

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://hotel-cancellation-prediction-yugal-poudel.streamlit.app/)
![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.9-F7931E?logo=scikitlearn&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-app-FF4B4B?logo=streamlit&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-API-000000?logo=flask)
![Docker](https://img.shields.io/badge/Docker-ready-2496ED?logo=docker&logoColor=white)

<p align="center"><img src="reports/figures/app_prediction.png" width="820" alt="Booking Check: a booking is checked and shown as High risk, with a to-do list and ways to lower the risk"></p>

**Contents:** [Why it matters](#-why-it-matters) · [Start the app](#-start-the-app-no-coding-needed) ·
[Put it online](#put-the-app-online) · [How to use it](#-how-to-use-it) ·
[Can I trust it?](#-can-i-trust-it) · [Good to know](#-good-to-know) ·
[For technical readers](#-for-technical-readers)

---

## 💡 Why it matters

* In the hotels this tool learned from, **more than 1 in 4 bookings were cancelled**, which was **one third of all booked room revenue**.
* A cancelled room that isn't sold again is money lost. But if staff know **on the day the booking is made** that it is risky,
  they can act early: ask for a deposit, send a reminder, ask about the guest's plans, or plan for overbooking.
* Booking Check does exactly that. Tested on real bookings, it **warned about 95 out of 100 cancellations** and would have
  **cut the money lost to cancellations by about three quarters (76%)**.

## 👥 Who it's for

| You are… | Use it to… |
|---|---|
| **Receptionist / reservations agent** | Check a new booking in under a minute and follow the to-do list. |
| **Front-office or revenue manager** | Check a whole list of upcoming arrivals at once, decide who to contact first, plan overbooking, and set how many warnings staff get. |
| **Hotel owner / general manager** | Read the plain-language tips about who cancels and why, and see how reliable the tool is. |
| **Developer / data scientist** | See [For technical readers](#-for-technical-readers) below. |

---

## ▶️ Start the app (no coding needed)

There are two ways to use Booking Check. Staff don't need to install anything with the first one.

### Option 1: use it online (easiest)

Open **[hotel-cancellation-prediction-yugal-poudel.streamlit.app](https://hotel-cancellation-prediction-yugal-poudel.streamlit.app/)**
in any web browser: on a computer, tablet or phone. Bookmark it. That's all.

*If the page says the app is asleep, click the button to wake it up and wait about a minute.
Want your own copy online for your hotel? See [Put the app online](#put-the-app-online) below.*

### Option 2: run it on your own computer

**On Windows:**

1. **Get the files.** On this GitHub page click the green **Code** button → **Download ZIP**, then right-click the ZIP → **Extract All**.
2. **Install Python (only once).** Download it from [python.org/downloads](https://www.python.org/downloads/) (version 3.11 or newer).
   During installation, **tick "Add python.exe to PATH"**.
3. **Double-click `start_app.bat`** in the project folder.
   * The first time, it sets everything up by itself (a few minutes; it needs internet).
   * Your web browser then opens **Booking Check** automatically. If not, open **http://localhost:8501**.
   * Keep the black window open while you use the app. **Close it to stop the app.**

**On Mac or Linux:** open a Terminal in the project folder and run `./start_app.sh`.

> **About guest information.** On your own computer (Option 2), nothing you type leaves the computer.
> In the online version (Option 1), the booking details are sent to the app's server only to be checked; the app does not save them.
> The app never asks for guest names, so **don't put names, emails or phone numbers in the spreadsheets you upload**.

---

<a id="put-the-app-online"></a>

## ☁️ Put the app online (one-time setup)

*For the person who looks after the app. Free, no server or coding needed. It uses
[Streamlit Community Cloud](https://streamlit.io/cloud).*

1. Make sure this project is on **GitHub** (this repository).
2. Go to **[share.streamlit.io](https://share.streamlit.io)** and sign in with your **GitHub** account.
3. Click **Create app** → **Deploy a public app from GitHub** (or "Yup, I have an app").
4. Fill in:
   * **Repository:** `Yugalpoudel07/hotel-cancellation-prediction`
   * **Branch:** `main`
   * **Main file path:** `app/streamlit_app.py`
   * **App URL:** choose a name, for example `booking-check` → `https://booking-check.streamlit.app`
5. Open **Advanced settings** and choose **Python 3.13** (or 3.12). Click **Save**, then **Deploy**.
6. Wait a few minutes while it installs. Booking Check then opens at your new link. **Share the link with your staff.**

**Good to know**

* **Updates are automatic.** Every change pushed to the `main` branch on GitHub appears in the online app within a minute or two.
* **Who can open it.** By default anyone with the link can use the app. To limit it to your staff, open the app's
  **Settings → Sharing** on share.streamlit.io and choose to invite only specific people (by email).
* **Sleeping app.** Free apps go to sleep when nobody has used them for a while. The next visitor sees a
  "wake up" button. Click it and wait about a minute.
* **Hotel computers without internet** can use [Option 2](#option-2-run-it-on-your-own-computer) instead.

---

## 🧭 How to use it

📖 **Step-by-step guide for staff, with pictures and FAQs: [docs/USER_GUIDE.md](docs/USER_GUIDE.md)**

The app has four pages, in the menu on the left:

| Page | What it does |
|---|---|
| **Check one booking** | Fill in the booking (dates, guests, how it was booked, deposit, price, special wishes) and press **Check this booking**. |
| **Check a list of bookings** | Download the example spreadsheet, fill in your bookings in Excel, upload it. The riskiest bookings come first, each with what to do. Download the checked list back to Excel. |
| **Tips for the team** | What past bookings tell us about who cancels, in everyday words. |
| **How reliable is it?** | How often the tool is right, and what that means for you. |

### What the answer means

| Answer | Meaning | What staff do |
|---|---|---|
| 🟢 **Low risk** | The guest will very likely arrive. | Nothing special. Treat as a normal booking; don't ask for a deposit. |
| 🟡 **Medium risk** | The booking might be cancelled. | Send a friendly confirmation now and a reminder 7 days before arrival; ask about their plans (late check-in, room wishes, transfer). |
| 🔴 **High risk** | The booking is likely to be cancelled. | Ask for a deposit (or offer a small discount for a non-refundable rate), confirm 30 and 7 days before arrival, and tell the reservations manager so the room can be counted when overbooking. |
| 🟢 **Safe** | Paid in advance, non-refundable. | Nothing: the hotel keeps the money even if the guest cancels. |

The answer also says, for example, *"Bookings like this one: about 6 in 10 get cancelled (for a typical booking it's about 3 in 10)."*
For risky bookings the app suggests **ways to lower the risk**, such as asking the guest about special wishes.

<p align="center"><img src="reports/figures/app_batch.png" width="820" alt="Check a list of bookings: 11 bookings checked, 3 high risk and 3 medium risk, sorted with the riskiest first"></p>

### ⚙️ Manager setting: how many warnings?

In the menu, **⚙️ Manager setting** lets a manager choose:

* **Catch almost every cancellation (recommended)**: the most warnings, so the fewest surprise empty rooms.
* **Balanced**: fewer warnings.
* **Only warn about the riskiest bookings**: the fewest warnings, but more cancellations slip through.

---

## ✅ Can I trust it?

The tool was tested on **4 months of real bookings it had never seen**, just as it would be used in real life:

* Out of every **100 bookings that were cancelled**, it had warned about **95** of them.
* Out of every **100 warnings**, about **50** really cancelled. The other half are "false alarms", **on purpose**:
  a friendly reminder email costs almost nothing, while an empty room costs a whole night's revenue.
* Following its advice would have cut the cost of cancellations by about **76%** compared with doing nothing.

## 📌 Good to know

* It learned from **two hotels in Portugal (2015–2017)**. Before relying on it at another hotel, it should be
  **re-trained on that hotel's own booking history** (a technical person can do this in about a minute, see below).
* It gives a **warning, not a certainty**. Always be polite: a guest flagged as "high risk" is still a guest.
* Some last-minute cancellations (illness, travel problems) can't be predicted by anyone.

## 🔑 Key lessons from 87,000 past bookings

1. **Bookings made far in advance cancel most.** Booked within a week of arrival: fewer than 1 in 10 cancel. Booked 6–12 months ahead: about 4 in 10.
2. **Online travel websites bring the most cancellations** (about 1 in 3), versus about 1 in 8 for direct and company bookings.
3. **Guests who make plans, come.** No special wishes: 1 in 3 cancel. Three or more wishes: fewer than 1 in 5.
4. **Returning guests are loyal** (fewer than 1 in 10 cancel). Guests who **cancelled before** cancel again about 7 in 10 times.
5. **Summer is the riskiest season**, with the highest prices and the most cancellations, especially at the resort.

---
---

# 🔬 For technical readers

Everything below is for developers and data scientists: how the model was built and evaluated, and how to run, test and deploy it.
Built as the final project for the **Mindrisers Institute of Technology Data Science certification**:
data audit → cleaning → EDA with statistical tests → leakage-free feature engineering → time-based model evaluation →
cost-optimised decisions → customer segmentation → Streamlit app, Flask REST API and Docker.

## 📊 Results at a glance

| | |
|---|---|
| **Data** | 87,223 unique real bookings from 2 hotels (Portugal, Jul 2015 – Aug 2017) |
| **The problem** | 27.5% of bookings cancel, representing **33% of booked room revenue** |
| **Final model** | Random Forest (best of 7 algorithms, time-series cross-validation + randomized search) |
| **Honest test score** (future months, never seen in training) | **ROC-AUC 0.827 · PR-AUC 0.680** |
| **At the cost-optimal threshold (0.17)** | Catches **95% of cancellations** (recall), 50% precision |
| **Business impact** (test period) | Expected cost of cancellations **−76%** vs. taking no action |

> The test period (May–Aug 2017) was touched **once**. The model was trained only on earlier bookings, as it would be in production.

**How the app words these numbers:** recall 95% → "warned about 95 out of 100 cancellations"; precision 50% → "about 50 out of 100 warnings
really cancelled"; probability → "about N in 10 bookings like this one get cancelled"; the 0.17 threshold → *Manager setting:
"Catch almost every cancellation"* (0.30 = "Balanced", 0.50 = "Only the riskiest"). Low risk = below the threshold,
Medium = threshold to 0.50, High = 0.50 and above.

## 🎯 Business problem

A cancelled booking that isn't re-sold is lost revenue. If the hotel knows a booking is risky **when it is made**, it can:
ask for a deposit, offer a non-refundable discount, send reminders, or overbook that date carefully.

**Decision framing:** a missed cancellation (empty room) costs much more than a false alarm (an unnecessary deposit request).
We set *cost(missed) = 1.0* and *cost(false alarm) = 0.2* booking-revenues and pick the decision threshold that minimises total cost,
instead of the default 0.5.

## 🔍 Key insights from the data

<p align="center"><img src="reports/figures/03_lead_time.png" width="820" alt="Cancellation rate by lead time"></p>

1. **Lead time is the #1 driver.** Bookings made within a week of arrival cancel **8%** of the time; 6–12 months ahead, **40%**.
2. **Online travel agencies are the risky channel.** Online TA bookings cancel **35%** of the time and cause most of the lost revenue (~9.3M);
   direct and corporate bookings cancel only **12–15%**. One agent alone brings ~29k bookings at a 40% cancellation rate.
3. **Engaged guests show up.** 0 special requests → 33% cancel; 3+ requests → under 20%. Repeat guests cancel only **8%**.
4. **History repeats.** Guests who cancelled before cancel again **68%** of the time.
5. **Summer = highest prices and highest cancellation risk**, especially at the resort.
6. **Data-quality red flags raised to the business:** "Non Refund" deposits cancel 95% of the time (likely group block releases),
   and bookings with a parking space *never* cancel (recorded at arrival, so excluded as leakage).

Every visual pattern was confirmed with **chi-square tests + Cramér's V** (categorical) and **Mann-Whitney U + effect sizes** (numeric),
and business questions were also answered in **SQL** (SQLite). Every column of the raw data is explained in plain words at the start of
[notebooks/01_data_audit.ipynb](notebooks/01_data_audit.ipynb).

## 🧪 Methodology

```mermaid
flowchart LR
    A[Raw data<br/>119,390 rows] --> B[Audit & cleaning<br/>−31,994 duplicates<br/>−impossible values]
    B --> C[Leakage removal<br/>5 'future' columns]
    C --> D[Time split<br/>train · valid · test]
    D --> E[7 models<br/>time-series CV]
    E --> F[Randomized search<br/>top 4 families]
    F --> G[Cost-based threshold<br/>on validation]
    G --> H[One-time test<br/>May–Aug 2017]
    H --> I[Refit on ALL data<br/>production model]
    I --> J[Booking Check app · Flask API · Docker]
```

### 1. Honest evaluation beats a high score
The *same model* gives very different scores depending on the evaluation setup:

| Evaluation setup | ROC-AUC |
|---|---|
| Random split, duplicates kept | 0.937 |
| Random split, duplicates removed | 0.887 |
| **Time split (train on past, test on future)** | **0.828** ← what the hotel will actually experience |
| *With leakage columns (e.g. `reservation_status`)* | *1.000 ← useless in production* |

<p align="center"><img src="reports/figures/02_time_split.png" width="760" alt="Time-based split and drifting cancellation rate"></p>

The cancellation rate **drifts upward** (25% → 35%), which is why a random split would be misleadingly optimistic and why the final model is retrained on the most recent data.

### 2. Leakage removed
`reservation_status`, `reservation_status_date`, `assigned_room_type`, `booking_changes` and `required_car_parking_spaces`
are not known at booking time. The last one was caught because **0% of 7,000 bookings with parking cancelled**, a signal too perfect to be real.

### 3. Model comparison (time-series cross-validation on the training period)

| Model | CV ROC-AUC (untuned) | CV ROC-AUC (tuned) |
|---|---|---|
| **Random Forest** | 0.808 ± 0.062 | **0.814** |
| Logistic Regression | 0.797 ± 0.046 | 0.807 |
| Hist Gradient Boosting | 0.796 ± 0.066 | 0.801 |
| LightGBM | 0.794 ± 0.068 | 0.800 |
| KNN (k=25) | 0.805 ± 0.019 | not tuned (slow, not explainable) |
| Decision Tree | 0.714 ± 0.086 | – |
| Naive Bayes | 0.676 ± 0.031 | – |

The top models are close. Logistic Regression even matches Random Forest on test PR-AUC, so it's a defensible simpler alternative.
Tuning added ~0.006–0.010 AUC: **data quality and leakage handling mattered far more than hyperparameters.**

### 4. Decisions from business costs, not 0.5
<p align="center"><img src="reports/figures/05_threshold_cost.png" width="620" alt="Expected cost vs threshold"></p>

The cost-minimising threshold (0.17) matches the theoretical optimum *C_FP / (C_FP + C_FN) = 0.2 / 1.2*. With the default 0.5 it would catch only 39% of cancellations (validation period).

### 5. Final model = same recipe retrained on all data
All decisions were frozen using train/validation/test. The reported scores come from a model trained **before** the test period.
The production model was then refit on **all** bookings, because recent data matters (adding 4 recent months lifted test ROC-AUC from 0.812 to 0.827).

### 6. Customer segmentation (unsupervised)
K-Means on booking behaviour (+ PCA for visualisation) finds four personas with very different risk:

| Segment | Share of bookings | Cancellation rate |
|---|---|---|
| Online planners | 51% | 35% |
| Families | 10% | 35% |
| Offline & direct bookers | 35% | 17% |
| Loyal repeat guests | 4% | 8% |

## 🖥️ How the app turns the model into plain language

The app (`app/streamlit_app.py`) never shows model jargon. `src/plain.py` sits between the staff and the model:

* **Form → model inputs.** "How was it booked?" sets `market_segment`, `distribution_channel` and `agent` together;
  arrival + departure dates give `lead_time`, `stays_in_weekend_nights` (Saturday and Sunday nights) and `stays_in_week_nights`;
  country names become ISO codes; "Breakfast included" becomes `BB`, and so on.
* **Probability → verdict.** Low / Medium / High risk, "about N in 10", and a to-do list (`plain.verdict`).
* **Ways to lower the risk** are what-if predictions limited to things staff can actually do (one more special request,
  a 10% discount), shown only when they lower the risk.
* **Non-refundable deposits are shown as "Safe"** without using the model: historically they were mostly group blocks released
  by agents (95% cancelled), so the model over-rates them, and the hotel keeps the money anyway.
* **Spreadsheet upload** (`plain.sheet_to_bookings`) reads the friendly columns of [app/example_bookings.csv](app/example_bookings.csv),
  accepts short answers ("Online", "None", "Yes"), and gives row-numbered error messages. The technical column format used by
  the API is accepted too.
* `.streamlit/config.toml` hides Streamlit's developer toolbar ("Deploy" button) so staff only see the tool.

## 📁 Project structure

```
hotel-cancellation-prediction/
├── start_app.bat / start_app.sh   # one-click start for non-technical users
├── app/
│   ├── streamlit_app.py           # Booking Check web app (staff-friendly)
│   └── example_bookings.csv       # example spreadsheet for "Check a list of bookings"
├── docs/
│   ├── USER_GUIDE.md              # step-by-step guide for hotel staff
│   └── Hotel_Cancellation_Prediction_Report.docx / .pdf   # full project report
├── notebooks/                     # the analysis story, executed with outputs
│   ├── 01_data_audit.ipynb                       # + plain-language data dictionary
│   ├── 02_data_cleaning.ipynb
│   ├── 03_eda.ipynb                              # + statistical tests + SQL
│   ├── 04_feature_engineering_and_selection.ipynb  # leakage & split experiments
│   ├── 05_modeling_and_evaluation.ipynb          # CV, tuning, threshold, test, final refit
│   └── 06_customer_segmentation.ipynb            # K-Means + PCA
├── src/                           # reusable production code
│   ├── config.py                  # paths, leakage list, split dates, business costs
│   ├── data.py                    # download, clean, time split
│   ├── features.py                # feature engineering + preprocessing pipeline
│   ├── evaluate.py                # metrics, cost, threshold, plots, chart style
│   ├── train.py                   # end-to-end training script
│   ├── predict.py                 # shared inference logic (app + API)
│   └── plain.py                   # plain-language layer: staff form/spreadsheet ↔ model, verdicts
├── api/app.py                     # Flask REST API
├── models/                        # final_model, segmentation, tuned params, metadata (incl. test metrics)
├── reports/figures/               # all charts and app screenshots
├── tests/test_pipeline.py         # pytest
├── .streamlit/config.toml         # hides developer controls in the app
├── Dockerfile
├── pyproject.toml                 # project metadata, lint and test settings
├── requirements.txt               # runtime: app + API (Streamlit Cloud, Docker)
└── requirements-dev.txt           # + notebooks, retraining, tests
```

## 🚀 How to run (developers)

**1. Set up** (Python 3.11+; commands for Windows PowerShell, use `source .venv/bin/activate` on macOS/Linux)
```bash
git clone https://github.com/Yugalpoudel07/hotel-cancellation-prediction.git
cd hotel-cancellation-prediction
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-dev.txt   # app + notebooks, retraining and tests
```
`requirements.txt` holds only what the app and API need to run (used by Streamlit Cloud, Docker and `start_app.bat`);
`requirements-dev.txt` adds LightGBM, matplotlib, seaborn, Jupyter and pytest.

**2. Get the data and (optionally) retrain**
```bash
python -m src.data          # downloads the dataset (~17 MB) and writes the cleaned file
python -m src.train         # rebuilds the models from the saved tuned parameters (~1 min)
python -m src.train --tune  # optional: re-runs the full hyperparameter search (slow)
```
To use the tool at another hotel, export its booking history in the same columns as the dataset, point `config.DATA_RAW` at it
and run the two commands above.

**3. Run the web app**
```bash
streamlit run app/streamlit_app.py      # opens http://localhost:8501
```
To host it online, see [Put the app online](#put-the-app-online) (Streamlit Community Cloud, main file `app/streamlit_app.py`).

**4. Run the REST API** (for connecting a booking engine or other systems; it returns the technical fields)
```bash
python api/app.py                        # http://localhost:5000
curl -X POST http://localhost:5000/predict -H "Content-Type: application/json" ^
     -d "{\"hotel\": \"City Hotel\", \"lead_time\": 200, \"market_segment\": \"Online TA\", \"adr\": 120}"
```
Response:
```json
{"cancel_probability": 0.43, "risk_band": "Medium", "will_cancel": true, "threshold": 0.17,
 "segment": "Online planners", "recommended_actions": ["Flag for the revenue team: likely cancellation.", "..."]}
```
Endpoints: `GET /health`, `GET /model-info`, `POST /predict` (one booking as an object, or many as a list).

**5. Docker**
```bash
docker build -t hotel-cancellation .
docker run -p 8501:8501 hotel-cancellation                      # Booking Check app
docker run -p 5000:5000 hotel-cancellation python api/app.py    # API
```

**6. Tests**
```bash
pytest -q
```

> If the saved model fails to load (different library versions), run `python -m src.data` then `python -m src.train`. This rebuilds it in about a minute.

## ⚠️ Limitations & next steps

* Two Portuguese hotels, 2015–2017: retrain before using elsewhere or today.
* The cancellation rate drifts, so probabilities run low in later periods. Monitor ROC-AUC and calibration monthly; retrain quarterly.
* `country` may be partly recorded at check-in; its influence should be monitored.
* Next data to collect: website behaviour, price changes after booking, and competitor prices. Error analysis shows that
  last-minute cancellations can't be predicted from booking data alone.
* Next for the app: connect it directly to the hotel's reservation system so bookings are checked automatically, without a spreadsheet.

## 📚 Dataset & credits

Nuno Antonio, Ana de Almeida, Luis Nunes (2019). *Hotel booking demand datasets.* **Data in Brief**, 22, 41–49.
[doi:10.1016/j.dib.2018.11.126](https://doi.org/10.1016/j.dib.2018.11.126), licensed **CC BY 4.0**.
CSV obtained via the [TidyTuesday](https://github.com/rfordatascience/tidytuesday/tree/master/data/2020/2020-02-11) mirror.

Built as the final certification project of the **Data Science training at Mindrisers Institute of Technology**, Kathmandu.

**Author:** Yugal Poudel · [GitHub](https://github.com/Yugalpoudel07)

## 📄 License

Code released under the [MIT License](LICENSE). The dataset is CC BY 4.0 (see credits above).
