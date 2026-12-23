"""Entraîne 3 modèles, les compare dans MLflow, sauvegarde le meilleur dans models/model.pkl."""
import json
import os
from pathlib import Path

import joblib
try:
    import mlflow
except ImportError:  # MLflow reste optionnel pour les tests locaux hors ligne
    mlflow = None
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split

SEED = 42
FEATURES = ["store_id", "dow", "month", "promo", "price"]
MAE_THRESHOLD = float(os.environ.get("MAE_THRESHOLD", "8.0"))  # porte de qualité

df = pd.read_csv("data/sales.csv")
X, y = df[FEATURES].to_numpy(), df["units"].to_numpy()
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=SEED)

models = {
    "ridge": Ridge(alpha=1.0),
    "random_forest": RandomForestRegressor(n_estimators=100, random_state=SEED, n_jobs=1),
    "gradient_boosting": GradientBoostingRegressor(random_state=SEED),
}

if mlflow is not None:
    mlflow.set_tracking_uri("sqlite:///mlflow.db")
    mlflow.set_experiment("ventes-prevision")
else:
    print("MLflow absent : entraînement effectué sans journalisation MLflow.")

best_name, best_mae, best_model = None, np.inf, None
for name, model in models.items():
    if mlflow is not None:
        run_context = mlflow.start_run(run_name=name)
    else:
        from contextlib import nullcontext
        run_context = nullcontext()
    with run_context:
        model.fit(X_tr, y_tr)
        mae = float(mean_absolute_error(y_te, model.predict(X_te)))
        if mlflow is not None:
            mlflow.log_param("model", name)
            mlflow.log_param("seed", SEED)
            mlflow.log_metric("mae", mae)
        print(f"{name:20s} MAE = {mae:.3f}")
        if mae < best_mae:
            best_name, best_mae, best_model = name, mae, model

Path("models").mkdir(exist_ok=True)
joblib.dump({"model": best_model, "features": FEATURES}, "models/model.pkl")
Path("metrics.json").write_text(json.dumps({"best_model": best_name, "mae": round(best_mae, 4)}, indent=2))
print(f"Meilleur modèle : {best_name} (MAE {best_mae:.3f})")

if best_mae > MAE_THRESHOLD:
    raise SystemExit(f"Porte de qualité échouée : MAE {best_mae:.2f} > {MAE_THRESHOLD}")
