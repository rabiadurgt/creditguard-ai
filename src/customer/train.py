"""
Müşteri modelini eğitir. Proje kökünden: python -m src.customer.train
"""

import json
from datetime import date
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold

from src.config.limits import REJECT_FROM, REVIEW_FROM
from src.customer.features import FEATURES, from_feature_store

STORE = "data/processed/train_feature_store.parquet"
MODEL_PATH = "artifacts/models/customer_model.txt"
METADATA_PATH = "artifacts/metadata/model_metadata.json"


def make_model():
    return lgb.LGBMClassifier(
        n_estimators=400, learning_rate=0.04, num_leaves=31,
        min_child_samples=100, colsample_bytree=0.7, subsample=0.8,
        subsample_freq=1, reg_lambda=3, random_state=42, verbosity=-1,
        monotone_constraints=list(FEATURES.values()),
    )


def main():
    store = pd.read_parquet(STORE)
    X, y = from_feature_store(store), store["TARGET"]

    scores, oof = [], np.zeros(len(y))
    for tr, va in StratifiedKFold(5, shuffle=True, random_state=42).split(X, y):
        model = make_model().fit(X.iloc[tr], y.iloc[tr])
        oof[va] = model.predict_proba(X.iloc[va])[:, 1]
        scores.append(roc_auc_score(y.iloc[va], oof[va]))
    print(f"5-Fold ROC-AUC: {np.mean(scores):.4f} (std {np.std(scores):.4f})")
    # Yalnızca modele göre gruplar; kurallar ve politikalar dahil değil
    groups = {}
    for name, mask in {
        "APPROVE": oof < REVIEW_FROM,
        "REVIEW": (oof >= REVIEW_FROM) & (oof < REJECT_FROM),
        "REJECT": oof >= REJECT_FROM,
    }.items():
        groups[name] = {"share": round(float(mask.mean()), 4),
                        "default_rate": round(float(y[mask].mean()), 4)}
        print(f"{name}: {mask.mean():.1%}, gerçek temerrüt {y[mask].mean():.1%}")

    make_model().fit(X, y).booster_.save_model(MODEL_PATH)
    Path(METADATA_PATH).write_text(json.dumps({
        "model_name": "LightGBM (müşteri modeli)",
        "dataset": "Home Credit Default Risk",
        "roc_auc": round(float(np.mean(scores)), 4),
        "roc_auc_std": round(float(np.std(scores)), 4),
        "default_rate": round(float(y.mean()), 4),
        "groups": groups,
        "validation": "5-Fold Cross Validation",
        "training_samples": len(y),
        "features": len(FEATURES),
        "training_date": date.today().isoformat(),
    }, indent=4, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
