"""Génère des ventes quotidiennes simulées (3 magasins, 2 ans). Graine fixe = résultat identique.

Usage :
    python scripts/generate_data.py                      # données normales
    python scripts/generate_data.py --price-shock 1.3    # hausse des prix de 30 % (démo dérive)
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
OUT = Path("data/sales.csv")


def generate(price_shock: float = 1.0) -> pd.DataFrame:
    rng = np.random.default_rng(SEED)
    dates = pd.date_range("2024-01-01", periods=730, freq="D")
    rows = []
    for store in (1, 2, 3):
        store_effect = {1: 0, 2: 15, 3: -10}[store]
        for d in dates:
            promo = int(rng.random() < 0.15)
            price = rng.normal(10.0, 0.8) * price_shock
            weekend = 1 if d.day_of_week >= 5 else 0
            season = 12 * np.sin(2 * np.pi * (d.day_of_year / 365))
            units = (
                80 + store_effect + 18 * weekend + season
                + 25 * promo - 6 * (price - 10.0 * price_shock) - 9 * (price - 10.0)
                + rng.normal(0, 4)
            )
            rows.append((d.date().isoformat(), store, d.day_of_week, d.month, promo,
                         round(price, 2), round(max(units, 0), 1)))
    return pd.DataFrame(rows, columns=["date", "store_id", "dow", "month", "promo", "price", "units"])


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--price-shock", type=float, default=1.0)
    args = p.parse_args()
    OUT.parent.mkdir(exist_ok=True)
    generate(args.price_shock).to_csv(OUT, index=False)
    print(f"{OUT} écrit (price_shock={args.price_shock})")
