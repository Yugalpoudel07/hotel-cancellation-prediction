# 📖 Booking Check: Guide for Hotel Staff

This guide is for receptionists, reservations agents and managers. You don't need any technical knowledge.

**Contents**
1. [What Booking Check does](#1-what-booking-check-does)
2. [Opening and closing the app](#2-opening-and-closing-the-app)
3. [Check one booking](#3-check-one-booking)
4. [Understanding the answer](#4-understanding-the-answer)
5. [Check a list of bookings](#5-check-a-list-of-bookings)
6. [Manager setting: how many warnings](#6-manager-setting-how-many-warnings)
7. [Tips for the team and How reliable is it?](#7-tips-for-the-team-and-how-reliable-is-it)
8. [Questions and answers](#8-questions-and-answers)

---

## 1. What Booking Check does

Some guests cancel their booking, and if the room isn't sold again, the hotel loses that money.
**Booking Check looks at a booking and tells you how likely it is to be cancelled**, based on what happened with
87,000 earlier bookings. It then tells you **what to do**, for example send a reminder or ask for a deposit.

It works best **on the day the booking is made**, so there is time to act.

---

## 2. Opening and closing the app

Your hotel uses Booking Check in one of two ways. Ask your manager which one.

**A. Online (most hotels):** open the **Booking Check link** your manager gave you (it ends in `.streamlit.app`)
in any web browser, on a computer, tablet or phone. Bookmark it. Nothing to install, nothing to close.

* If you see a message that the app is **asleep**, click the button to wake it up and wait about a minute.
  This happens when nobody has used it for a while.

**B. On this computer:** double-click **`start_app.bat`** in the Booking Check folder.

* The very first time, it prepares itself. This takes a few minutes and needs internet. After that it starts in seconds.
* A black window opens, and then your web browser shows **Booking Check**.
  If the browser doesn't open by itself, type **http://localhost:8501** in the address bar.
* **To close it:** close the browser tab, then close the black window.

*First-time setup for B (only once, usually done by IT): install Python from [python.org/downloads](https://www.python.org/downloads/)
and tick "Add python.exe to PATH" during installation.*

---

## 3. Check one booking

Click **Check one booking** in the menu on the left (this is the page that opens first).

![The Check one booking form](../reports/figures/app_screenshot.png)

Fill in the form. Every field has an everyday meaning:

| Field | What to enter |
|---|---|
| **Hotel** | City hotel or Resort hotel. |
| **Date the booking was made** | The day the guest booked (usually today). |
| **Arrival date / Departure date** | Check-in and check-out dates. The app works out the number of nights, and how far ahead the guest booked, by itself. |
| **Adults / Children and babies** | Number of guests. |
| **Guest's country** | Where the guest comes from. Choose *Other / not known* if you don't know. |
| **Times this guest has stayed with us before** | 0 for a new guest. |
| **Times this guest has cancelled with us before** | 0 if none, or if you don't know. |
| **How was it booked?** | *Online travel website* (Booking.com, Expedia…), *Travel agent / tour operator*, *Directly with the hotel* (phone, email, walk-in, our own website), *Company / corporate account*, or *Group booking*. |
| **Deposit** | *No deposit*, *Refundable deposit*, or *Paid in advance, non-refundable*. |
| **Room price per night** | The price the guest pays per night. |
| **Meals** | Room only, Breakfast included, Breakfast + dinner, or All meals. |
| **Special wishes from the guest** | How many requests the guest made: late check-in, high floor, extra bed, cot, airport transfer, etc. |
| **More details (optional)** | *Type of booking*: leave it on *Individual / family* unless the room is part of a group or a contract. |

Then press the blue **🔍 Check this booking** button.

**If you see a red message,** something in the form doesn't add up, for example the departure date is before the arrival date.
Correct it and press the button again.

---

## 4. Understanding the answer

![A checked booking showing High risk, a to-do list and ways to lower the risk](../reports/figures/app_prediction.png)

The coloured box gives the answer at a glance:

| Answer | Meaning | What to do |
|---|---|---|
| 🟢 **Low risk** | The guest will very likely arrive. | Nothing special. Treat it as a normal booking and don't ask for a deposit. |
| 🟡 **Medium risk** | The booking might be cancelled. | Send a friendly confirmation email now and a reminder 7 days before arrival. Ask about their plans (late check-in, room wishes, airport transfer). |
| 🔴 **High risk** | The booking is likely to be cancelled. | Ask for a deposit, or offer a small discount for a non-refundable rate. Confirm the booking about 30 and 7 days before arrival. Tell the reservations manager. |
| 🟢 **Safe** | Paid in advance and non-refundable. | Nothing. The hotel keeps the money even if the guest cancels. |

Under the coloured box you will find:

* **"Bookings like this one: about 6 in 10 get cancelled"**: out of 10 similar bookings in the past, about 6 were cancelled.
  For comparison, a typical booking is about 3 in 10.
* **✅ What to do**: the steps to follow for this booking, in order.
* **💡 Ways to lower the risk** (for medium and high risk): simple things you can do now and how much they would help.
  For example, asking the guest about special wishes often lowers the risk noticeably.

> **Be polite to every guest.** "High risk" is a warning, not an accusation. Most of the steps (a confirmation,
> a reminder, asking about their plans) are simply good service.

---

## 5. Check a list of bookings

Use this to check many bookings at once, for example **every guest arriving next month**. Click **Check a list of bookings** in the menu.

1. Click **⬇️ Download the example file** and open it in **Excel**.
2. Replace the example rows with your own bookings, one row per booking. **Keep the column titles in the first row.**
3. In Excel choose **File → Save As**, pick **CSV** as the file type, and save.
4. Drag the saved file into the box **Drop your bookings file here** (or click **Upload** and choose it).

![A checked list of bookings, riskiest first](../reports/figures/app_batch.png)

The app shows how many bookings are high and medium risk, and lists the **riskiest bookings first**, each with
**what to do**. Work from the top of the list down. Click **⬇️ Download the checked list** to save the result and open it in Excel.

**What to write in each column of the spreadsheet:**

| Column | What to write | Example |
|---|---|---|
| Booking reference | Your own booking number (optional, copied into the result) | BK-1001 |
| Hotel | City hotel or Resort hotel | City hotel |
| Date booked | Date the booking was made, as year-month-day | 2027-01-05 |
| Arrival date | Check-in date, as year-month-day | 2027-01-28 |
| Departure date | Check-out date, as year-month-day | 2027-02-01 |
| Adults | Number of adults | 2 |
| Children | Number of children and babies | 0 |
| Country | Country name, or its 3-letter code | Germany *or* DEU |
| Booked through | Online travel website, Travel agent, Direct, Company, or Group | Online travel website |
| Deposit | None, Refundable, or Non-refundable | None |
| Price per night | Room price per night | 110 |
| Meal | Room only, Breakfast, Breakfast + dinner, or All meals | Breakfast |
| Special requests | Number of special wishes | 1 |
| Stayed with us before | Yes or No | No |
| Previous cancellations | How many times this guest cancelled before | 0 |

Only **Arrival date** and **Departure date** are required. If another column is missing or empty, a sensible default is used.
If the app can't read your file, it tells you **which row** has the problem (for example a date it can't read).

---

## 6. Manager setting: how many warnings

In the menu on the left, open **⚙️ Manager setting**. A manager can choose how cautious the app is:

| Setting | Effect |
|---|---|
| **Catch almost every cancellation (recommended)** | The most warnings. Almost no cancellation comes as a surprise, but staff will also contact some guests who would have come anyway. |
| **Balanced** | Fewer warnings, while still catching most cancellations. |
| **Only warn about the riskiest bookings** | The fewest warnings. Staff contact only the most likely cancellations, but more cancellations slip through. |

Why is the recommended setting so cautious? A reminder email costs almost nothing, while an empty room costs a full
night's revenue. So it's worth a few extra reminders to catch almost every cancellation.

---

## 7. Tips for the team and How reliable is it?

* **Tips for the team** explains, in everyday words, which bookings tend to cancel: bookings made far in advance,
  bookings from online travel websites, guests without special wishes, guests who cancelled before, and summer bookings.
  Click **See the chart** under a tip to see the numbers.
* **How reliable is it?** explains how the tool was tested. In short: it warned about **95 out of 100** cancellations,
  about **half of its warnings** were real cancellations (the rest are deliberate, low-cost "false alarms"),
  and following its advice would have cut the money lost to cancellations by about **76%**.

---

## 8. Questions and answers

**Do I have to fill in every field?**
No. If you don't know something (the country, or previous stays), leave the default. The answer will still be useful.

**A regular, trusted guest got "High risk". Why?**
The tool only sees the booking details, not your personal knowledge of the guest. If they are a returning guest, make sure
*Times this guest has stayed with us before* is filled in, since returning guests are much less likely to cancel.
Your own judgement always comes first.

**Why is a non-refundable booking always "Safe"?**
Because the money is already paid and won't be refunded, so a cancellation doesn't cost the hotel anything.

**Is the guest's information sent anywhere?**
The app never asks for names, emails or phone numbers, and it doesn't save what you type.
In the **online** version, the booking details travel to the app's server only to be checked.
When it runs **on your own computer**, nothing leaves the computer.
Either way, **don't put guest names or contact details in the spreadsheets you upload**: the app doesn't need them.

**Does it need internet?**
The online version does. The version on your own computer needs internet only the very first time, to set itself up.

**The browser says "This site can't be reached".**
Online version: check your internet connection and the link. On your own computer: the app isn't running.
Double-click `start_app.bat` again and keep the black window open.

**The app is from hotels in Portugal. Does it work for our hotel?**
The lessons (booking far ahead, online travel websites, special wishes) are common to most hotels, but the exact numbers differ.
For the best results, ask your technical contact to re-train it on your hotel's own booking history (see the main README).

**Who do I contact if something goes wrong?**
Your IT or technical contact. The technical details are in the main [README](../README.md#-for-technical-readers).
