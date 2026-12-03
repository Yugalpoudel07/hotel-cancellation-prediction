# Container for the Streamlit app (default) or the Flask API.
#   docker build -t hotel-cancellation .
#   docker run -p 8501:8501 hotel-cancellation                         -> Streamlit on http://localhost:8501
#   docker run -p 5000:5000 hotel-cancellation python api/app.py       -> REST API on http://localhost:5000
FROM python:3.12-slim

# OpenMP runtime used by scikit-learn for parallel processing
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Only what is needed to serve predictions (no raw data, no notebooks)
COPY src/ src/
COPY app/ app/
COPY .streamlit/ .streamlit/
COPY api/ api/
COPY models/ models/
COPY reports/figures/ reports/figures/

EXPOSE 8501 5000
CMD ["streamlit", "run", "app/streamlit_app.py", "--server.port=8501", "--server.address=0.0.0.0"]
