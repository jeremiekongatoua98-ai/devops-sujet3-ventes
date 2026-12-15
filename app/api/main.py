"""Squelette API de prévision (rôle 4 : à remplacer par le vrai modèle)."""
from fastapi import FastAPI

app = FastAPI(title="API prévision des ventes")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/predict")
def predict(store_id: int = 1):
    # TODO rôle 4 : charger MODEL_PATH et prédire les 7 jours suivants
    return {"store_id": store_id, "forecast_7d": [100.0] * 7}
