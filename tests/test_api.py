import sys
from pathlib import Path

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app" / "api"))
import os

os.environ["MODEL_PATH"] = str(Path(__file__).resolve().parents[1] / "models" / "model.pkl")
import main  # noqa: E402

client = TestClient(main.app)


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_predict_returns_7_days():
    body = client.get("/predict", params={"store_id": 2, "price": 10, "promo": 1}).json()
    assert len(body["forecast_7d"]) == 7 and all(v > 0 for v in body["forecast_7d"])


def test_higher_price_lowers_sales():
    low = sum(client.get("/predict", params={"price": 9}).json()["forecast_7d"])
    high = sum(client.get("/predict", params={"price": 13}).json()["forecast_7d"])
    assert high < low


def test_metrics_exposed():
    client.get("/health")
    text = client.get("/metrics").text
    assert "http_requests_total" in text and "http_request_duration_seconds" in text
