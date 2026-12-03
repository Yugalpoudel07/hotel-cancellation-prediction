#!/usr/bin/env sh
# Booking Check: run ./start_app.sh to open the app (Mac / Linux).
# The first time, it installs what the app needs (takes a few minutes).
# Keep the Terminal window open while you use the app; press Ctrl+C to stop.
set -e
cd "$(dirname "$0")"

if [ ! -x .venv/bin/python ]; then
    if ! command -v python3 >/dev/null 2>&1; then
        echo "Python is not installed. Install Python 3.11 or newer from https://www.python.org/downloads/ and run this again."
        exit 1
    fi
    echo "First start: setting up Booking Check. This takes a few minutes, please wait..."
    python3 -m venv .venv
    .venv/bin/python -m pip install --quiet --upgrade pip
    .venv/bin/python -m pip install --quiet -r requirements.txt
fi

echo "Booking Check is starting at http://localhost:8501 (your browser will open)."
echo "Keep this window open while you use the app. Press Ctrl+C to stop."
( sleep 6; (command -v open >/dev/null && open http://localhost:8501) || xdg-open http://localhost:8501 ) >/dev/null 2>&1 &
exec .venv/bin/python -m streamlit run app/streamlit_app.py --server.headless true
