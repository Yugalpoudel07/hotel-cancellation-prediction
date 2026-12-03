"""
Model training: candidate models, cross-validated comparison, tuning, threshold
selection, honest test evaluation and the final refit on all data.

Run end to end (reproduces models/ from scratch):
    python -m src.train            # uses tuned params saved by notebook 05 if present
    python -m src.train --tune     # re-runs hyperparameter search (slower)

Evaluation protocol (the heart of the project):
    1. Compare model families with time-series cross-validation on TRAIN.
    2. Tune the best family's hyperparameters, again with CV on TRAIN.
    3. Fit on TRAIN, choose the business threshold on VALIDATION.
    4. Refit on TRAIN+VALIDATION and score the TEST set exactly once -> reported numbers.
    5. Freeze every decision, refit on ALL data -> production model.
"""
from __future__ import annotations

import argparse
import json
import time
from datetime import datetime

import joblib
import numpy as np
import pandas as pd
from scipy.stats import loguniform, randint, uniform
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import RandomizedSearchCV, TimeSeriesSplit, cross_validate
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier

from src import config, data, evaluate, features

try:  # LightGBM is optional: the project still runs with scikit-learn only
    from lightgbm import LGBMClassifier
except ImportError:  # pragma: no cover
    LGBMClassifier = None

RS = config.RANDOM_STATE
BEST_PARAMS_PATH = config.BEST_PARAMS_PATH


def get_models() -> dict:
    """Candidate models, from simplest to most flexible."""
    models = {
        "Logistic Regression": LogisticRegression(max_iter=2000),
        "Naive Bayes": GaussianNB(),
        "KNN (k=25)": KNeighborsClassifier(n_neighbors=25, n_jobs=-1),
        "Decision Tree": DecisionTreeClassifier(max_depth=10, random_state=RS),
        "Random Forest": RandomForestClassifier(n_estimators=300, min_samples_leaf=2,
                                                n_jobs=-1, random_state=RS),
        "Hist Gradient Boosting": HistGradientBoostingClassifier(random_state=RS),
    }
    if LGBMClassifier is not None:
        models["LightGBM"] = LGBMClassifier(n_estimators=400, learning_rate=0.05,
                                            verbose=-1, random_state=RS)
    return models


def time_cv(n_splits: int = 4) -> TimeSeriesSplit:
    """Expanding-window CV: each fold trains on the past and validates on the next block.
    Requires the data to be sorted by arrival date (data.clean() does this)."""
    return TimeSeriesSplit(n_splits=n_splits)


def compare_models(X, y, models: dict | None = None, cv=None) -> pd.DataFrame:
    """Cross-validate every candidate and return a tidy results table."""
    models = models or get_models()
    cv = cv or time_cv()
    rows = []
    for name, model in models.items():
        start = time.time()
        res = cross_validate(features.make_pipeline(model), X, y, cv=cv, n_jobs=1,
                             scoring=["roc_auc", "average_precision", "f1", "recall", "precision"])
        rows.append({
            "model": name,
            "roc_auc_mean": res["test_roc_auc"].mean(), "roc_auc_std": res["test_roc_auc"].std(),
            "pr_auc_mean": res["test_average_precision"].mean(),
            "f1@0.5": res["test_f1"].mean(), "recall@0.5": res["test_recall"].mean(),
            "precision@0.5": res["test_precision"].mean(),
            "seconds": time.time() - start,
        })
        print(f"  {name:24s} ROC-AUC {rows[-1]['roc_auc_mean']:.3f} ± {rows[-1]['roc_auc_std']:.3f}")
    return pd.DataFrame(rows).sort_values("roc_auc_mean", ascending=False).reset_index(drop=True)


# Search spaces for the models we tune
SEARCH_SPACES = {
    "Logistic Regression": (
        LogisticRegression(max_iter=3000, solver="liblinear"),
        {"model__C": loguniform(1e-3, 10), "model__penalty": ["l1", "l2"],
         "model__class_weight": [None, "balanced"]},
    ),
    "Random Forest": (
        RandomForestClassifier(n_jobs=-1, random_state=RS),
        {"model__n_estimators": randint(150, 300), "model__max_depth": [None, 12, 20, 30],
         "model__min_samples_leaf": randint(1, 10), "model__max_features": ["sqrt", 0.3, 0.5]},
    ),
    "Hist Gradient Boosting": (
        HistGradientBoostingClassifier(random_state=RS),
        {"model__learning_rate": loguniform(0.02, 0.3), "model__max_iter": randint(150, 600),
         "model__max_leaf_nodes": randint(15, 80), "model__min_samples_leaf": randint(10, 120),
         "model__l2_regularization": loguniform(1e-3, 10)},
    ),
}
if LGBMClassifier is not None:
    SEARCH_SPACES["LightGBM"] = (
        LGBMClassifier(verbose=-1, random_state=RS),
        {"model__n_estimators": randint(200, 800), "model__learning_rate": loguniform(0.01, 0.2),
         "model__num_leaves": randint(15, 100), "model__min_child_samples": randint(10, 150),
         "model__subsample": uniform(0.6, 0.4), "model__subsample_freq": [1],
         "model__colsample_bytree": uniform(0.5, 0.5), "model__reg_lambda": loguniform(1e-3, 10)},
    )


def tune(name: str, X, y, n_iter: int = 25, cv=None) -> RandomizedSearchCV:
    """Randomized search (more efficient than a full grid for many hyperparameters)."""
    estimator, space = SEARCH_SPACES[name]
    if name == "Random Forest":       # slowest to train: fewer candidates keep runtime reasonable
        n_iter = max(5, n_iter // 3)
    search = RandomizedSearchCV(features.make_pipeline(estimator), space, n_iter=n_iter,
                                scoring="roc_auc", cv=cv or time_cv(), n_jobs=-1,
                                random_state=RS, refit=False)
    search.fit(X, y)
    return search


def build_model(name: str, params: dict):
    """Rebuild a fresh, unfitted pipeline from a model name and tuned params."""
    estimator, _ = SEARCH_SPACES[name]
    pipe = features.make_pipeline(estimator)
    pipe.set_params(**params)
    return pipe


def run(tune_models: bool = False, n_iter: int = 25) -> dict:
    df = data.clean(data.load_raw())
    train, valid, test = data.time_split(df)
    X_tr, y_tr = data.xy(train)
    X_va, y_va = data.xy(valid)
    X_te, y_te = data.xy(test)

    # --- 1 & 2: choose model family + hyperparameters -------------------------
    if tune_models or not BEST_PARAMS_PATH.exists():
        results = {}
        for name in SEARCH_SPACES:
            print(f"Tuning {name} ...")
            s = tune(name, X_tr, y_tr, n_iter=n_iter)
            results[name] = {"cv_roc_auc": s.best_score_, "params": s.best_params_}
            print(f"  best CV ROC-AUC {s.best_score_:.4f}")
        best_name = max(results, key=lambda k: results[k]["cv_roc_auc"])
        best = {"model_name": best_name, **results[best_name], "all_results": results}
        config.MODELS_DIR.mkdir(exist_ok=True)
        BEST_PARAMS_PATH.write_text(json.dumps(best, indent=2, default=_to_builtin))
    best = json.loads(BEST_PARAMS_PATH.read_text())
    name, params = best["model_name"], best["params"]
    print(f"Selected model: {name}")

    # --- 3: threshold chosen on validation ------------------------------------
    m_train = build_model(name, params).fit(X_tr, y_tr)
    p_va = m_train.predict_proba(X_va)[:, 1]
    threshold, _ = evaluate.best_threshold(y_va, p_va)
    print(f"Cost-optimal threshold on validation: {threshold:.2f}")

    # --- 4: honest test evaluation (model trained on train+valid) -------------
    X_trva = pd.concat([X_tr, X_va])
    y_trva = pd.concat([y_tr, y_va])
    eval_model = build_model(name, params).fit(X_trva, y_trva)
    p_te = eval_model.predict_proba(X_te)[:, 1]
    test_metrics = evaluate.classification_metrics(y_te, p_te, threshold)
    test_metrics["cost_per_booking"] = evaluate.business_cost(y_te, p_te, threshold)
    test_metrics["cost_no_model"] = evaluate.business_cost(y_te, np.zeros(len(y_te)), 0.5)
    print("Test metrics:", {k: round(v, 4) for k, v in test_metrics.items()})
    # The evaluation model is not saved: its honest test metrics go into the metadata,
    # and it can be rebuilt exactly (fixed seed) by re-running this script.

    # --- 5: freeze decisions, refit on ALL data for production ----------------
    X_all, y_all = data.xy(df)
    final_model = build_model(name, params).fit(X_all, y_all)
    joblib.dump(final_model, config.FINAL_MODEL_PATH, compress=3)   # compressed: keeps the file small for GitHub

    metadata = {
        "model_name": name,
        "params": params,
        "threshold": threshold,
        "cost_false_negative": config.COST_FALSE_NEGATIVE,
        "cost_false_positive": config.COST_FALSE_POSITIVE,
        "cv_roc_auc": best["cv_roc_auc"],
        "test_metrics": test_metrics,
        "n_train_rows_final": len(df),
        "base_cancel_rate": float(y_all.mean()),
        "data_period": [str(df["arrival_date"].min().date()), str(df["arrival_date"].max().date())],
        "trained_at": datetime.now().isoformat(timespec="seconds"),
        "input_columns": features.INPUT_COLUMNS,
        "category_options": {c: sorted(df[c].astype(str).unique().tolist())
                             for c in ["hotel", "meal", "market_segment", "distribution_channel",
                                       "reserved_room_type", "deposit_type", "customer_type"]},
        "top_countries": df["country"].value_counts().head(40).index.tolist(),
        "top_agents": [int(a) for a in df["agent"].value_counts().head(40).index],
    }
    config.METADATA_PATH.write_text(json.dumps(metadata, indent=2, default=_to_builtin))
    print(f"Saved {config.FINAL_MODEL_PATH.name} and {config.METADATA_PATH.name}")
    return metadata


def _to_builtin(o):
    """Make numpy types JSON-serialisable."""
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    raise TypeError(type(o))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train the hotel cancellation model.")
    parser.add_argument("--tune", action="store_true", help="re-run hyperparameter search")
    parser.add_argument("--n-iter", type=int, default=25, help="random-search iterations per model")
    args = parser.parse_args()
    run(tune_models=args.tune, n_iter=args.n_iter)
