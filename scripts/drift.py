"""Détection de dérive sur le prix (et les ventes) par rapport à une référence.

    python scripts/drift.py --save-reference   # fige les statistiques de référence
    python scripts/drift.py                     # compare ; code de sortie 1 si dérive
"""
import argparse
import json
import sys
from pathlib import Path

import pandas as pd

REF = Path("data/reference_stats.json")
SEUIL_Z = 0.5  # décalage de la moyenne, en écarts-types de la référence


def stats(df: pd.DataFrame) -> dict:
    return {c: {"mean": float(df[c].mean()), "std": float(df[c].std())} for c in ("price", "units")}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--save-reference", action="store_true")
    args = p.parse_args()
    df = pd.read_csv("data/sales.csv")
    if args.save_reference:
        REF.write_text(json.dumps(stats(df), indent=2))
        print(f"Référence écrite dans {REF}")
        sys.exit(0)
    ref, cur = json.loads(REF.read_text()), stats(df)
    drift = False
    for col in ("price", "units"):
        z = abs(cur[col]["mean"] - ref[col]["mean"]) / ref[col]["std"]
        flag = z > SEUIL_Z
        drift |= flag
        print(f"{col:6s} moyenne {ref[col]['mean']:.2f} -> {cur[col]['mean']:.2f}  z={z:.2f}  {'DÉRIVE' if flag else 'ok'}")
    sys.exit(1 if drift else 0)
