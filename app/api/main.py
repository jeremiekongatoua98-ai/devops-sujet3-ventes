"""API de prévision des ventes avec métriques Prometheus."""
import logging
import os
import time
from datetime import date, timedelta
from pathlib import Path

import joblib
import numpy as np
from fastapi import FastAPI, HTTPException, Query, Request, Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Gauge, Histogram, generate_latest

logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"))
log = logging.getLogger("ventes-api")
MODEL_PATH = Path(os.getenv("MODEL_PATH", str(Path(__file__).resolve().parent.parent.parent / "models" / "model.pkl")))

app = FastAPI(title="API de prévision des ventes", version="1.0.0")
REQUESTS = Counter("http_requests_total", "Nombre de requêtes HTTP", ["method", "path", "status"])
LATENCY = Histogram("http_request_duration_seconds", "Durée des requêtes HTTP", ["path"])
PREDICTIONS = Counter("predictions_total", "Nombre de prévisions produites", ["store_id"])
MODEL_AVAILABLE = Gauge("model_available", "1 si le modèle de prévision est disponible")
_bundle = None


def get_model():
    """Charge le modèle une seule fois par processus."""
    global _bundle
    if _bundle is None:
        if not MODEL_PATH.is_file():
            MODEL_AVAILABLE.set(0)
            raise HTTPException(status_code=503, detail=f"Modèle absent : {MODEL_PATH}. Exécutez python scripts/train.py.")
        try:
            _bundle = joblib.load(MODEL_PATH)
            if not isinstance(_bundle, dict) or "model" not in _bundle:
                raise ValueError("format du modèle invalide")
            MODEL_AVAILABLE.set(1)
        except Exception as exc:
            MODEL_AVAILABLE.set(0)
            log.exception("Impossible de charger le modèle")
            raise HTTPException(status_code=503, detail="Le modèle est illisible ou incompatible.") from exc
    return _bundle


@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    started = time.perf_counter()
    status = 500
    try:
        response = await call_next(request)
        status = response.status_code
        return response
    finally:
        route = request.scope.get("route")
        path = route.path if route else request.url.path
        LATENCY.labels(path).observe(time.perf_counter() - started)
        REQUESTS.labels(request.method, path, str(status)).inc()


def log_prediction(store_id: int, price: float, total: float) -> None:
    """Enregistre la prévision dans MySQL sans rendre l'API dépendante de la base."""
    required = ("MYSQL_HOST", "MYSQL_USER", "MYSQL_PASSWORD", "MYSQL_DATABASE")
    if not all(os.getenv(key) for key in required):
        return
    try:
        import pymysql

        conn = pymysql.connect(
            host=os.environ["MYSQL_HOST"],
            port=int(os.getenv("MYSQL_PORT", "3306")),
            user=os.environ["MYSQL_USER"],
            password=os.environ["MYSQL_PASSWORD"],
            database=os.environ["MYSQL_DATABASE"],
            connect_timeout=2,
            read_timeout=2,
            write_timeout=2,
        )
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "CREATE TABLE IF NOT EXISTS predictions ("
                    "id INT AUTO_INCREMENT PRIMARY KEY, ts TIMESTAMP DEFAULT CURRENT_TIMESTAMP, "
                    "store_id INT NOT NULL, price FLOAT NOT NULL, total_7d FLOAT NOT NULL)"
                )
                cur.execute(
                    "INSERT INTO predictions (store_id, price, total_7d) VALUES (%s, %s, %s)",
                    (store_id, price, total),
                )
            conn.commit()
        finally:
            conn.close()
    except Exception as exc:  # la base est facultative pour la disponibilité de la prévision
        log.warning("Enregistrement MySQL ignoré : %s", exc)


@app.get("/")
def root():
    return {"service": "API de prévision des ventes", "docs": "/docs", "health": "/health"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/ready")
def ready():
    get_model()
    return {"status": "ready", "model": str(MODEL_PATH)}


@app.get("/predict")
def predict(
    store_id: int = Query(default=1, ge=1, le=3),
    price: float = Query(default=10.0, gt=0, le=10000),
    promo: int = Query(default=0, ge=0, le=1),
):
    bundle = get_model()
    days = [date.today() + timedelta(days=i) for i in range(1, 8)]
    features = np.asarray([[store_id, d.weekday(), d.month, promo, price] for d in days], dtype=float)
    values = bundle["model"].predict(features)
    forecast = [round(max(0.0, float(value)), 1) for value in values]
    PREDICTIONS.labels(str(store_id)).inc()
    log_prediction(store_id, price, sum(forecast))
    return {
        "store_id": store_id,
        "price": price,
        "promo": bool(promo),
        "dates": [day.isoformat() for day in days],
        "forecast_7d": forecast,
        "total_7d": round(sum(forecast), 1),
    }


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
