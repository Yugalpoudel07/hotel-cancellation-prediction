"""
Flask REST API for the cancellation model.

Run:   python api/app.py                     (http://localhost:5000)
Test:  curl -X POST http://localhost:5000/predict -H "Content-Type: application/json" \
            -d '{"hotel": "City Hotel", "lead_time": 120, "market_segment": "Online TA", "adr": 110}'

Endpoints
  GET  /             -> list of endpoints and an example request
  GET  /health       -> service status
  GET  /model-info   -> model name, threshold, test metrics
  POST /predict      -> one booking (JSON object) or many (JSON list); missing optional fields use defaults
"""
import sys
from pathlib import Path

from flask import Flask, jsonify, request

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src import predict as P  # noqa: E402

app = Flask(__name__)


@app.get("/")
def index():
    """Landing page: lists the endpoints so a browser visit doesn't return 404."""
    return jsonify(
        service="Hotel booking cancellation prediction API",
        endpoints={
            "GET /health": "service status",
            "GET /model-info": "model name, decision threshold and test metrics",
            "POST /predict": "send one booking (JSON object) or many (JSON list) to get cancellation risk",
        },
        example_request={
            "url": "/predict",
            "method": "POST",
            "body": {"hotel": "City Hotel", "lead_time": 200, "market_segment": "Online TA", "adr": 120},
        },
        note="Fields you leave out get sensible defaults; see GET /model-info for all input columns.",
    )


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/model-info")
def model_info():
    _, meta = P.load_model()
    keys = ["model_name", "threshold", "test_metrics", "data_period", "trained_at", "input_columns"]
    return jsonify({k: meta[k] for k in keys})


@app.post("/predict")
def predict():
    payload = request.get_json(silent=True)
    if payload is None:
        return jsonify(error="Send a JSON object (one booking) or a list of objects."), 400
    try:
        results = P.predict(payload)
    except (ValueError, TypeError, KeyError) as exc:
        return jsonify(error=str(exc)), 422
    return jsonify(results[0] if isinstance(payload, dict) else results)


if __name__ == "__main__":
    P.load_model()                     # fail fast if the model file is missing
    app.run(host="0.0.0.0", port=5000)
