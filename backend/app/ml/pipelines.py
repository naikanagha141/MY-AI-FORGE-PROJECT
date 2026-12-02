"""Traditional ML Engineering Intelligence: Effort, Risk, and Defect models (Scikit-learn)."""

from __future__ import annotations

import importlib.util
from dataclasses import dataclass
from typing import Any

MIN_TRAINING_SAMPLES = 15


@dataclass(frozen=True, slots=True)
class MLTaskReport:
    task_name: str
    status: str  # TRAINED_AND_EVALUATED | INSUFFICIENT_DATA | DEPENDENCY_MISSING
    sample_count: int
    best_model: str | None
    metrics: dict[str, float]
    message: str


def evaluate_effort_estimation(records: list[dict[str, float]]) -> MLTaskReport:
    """Train and cross-validate effort regression models only when sufficient real data exists."""
    if len(records) < MIN_TRAINING_SAMPLES:
        return MLTaskReport(
            task_name="effort_estimation",
            status="INSUFFICIENT_DATA",
            sample_count=len(records),
            best_model=None,
            metrics={},
            message=f"Need at least {MIN_TRAINING_SAMPLES} labeled tasks; received {len(records)}.",
        )
    if importlib.util.find_spec("sklearn") is None:
        return MLTaskReport(
            task_name="effort_estimation",
            status="DEPENDENCY_MISSING",
            sample_count=len(records),
            best_model=None,
            metrics={},
            message="scikit-learn is not installed in the current environment.",
        )

    import numpy as np
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.linear_model import Ridge
    from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
    from sklearn.model_selection import KFold, cross_val_predict

    x = np.array(
        [[r["story_points"], r["dependency_count"], r["complexity_score"]] for r in records],
        dtype=float,
    )
    y = np.array([r["actual_hours"] for r in records], dtype=float)
    cv = KFold(n_splits=min(5, len(records)), shuffle=True, random_state=42)

    candidates: dict[str, Any] = {
        "ridge": Ridge(alpha=1.0),
        "random_forest": RandomForestRegressor(n_estimators=50, random_state=42),
    }
    best_name = ""
    best_mae = float("inf")
    best_metrics: dict[str, float] = {}
    for name, model in candidates.items():
        preds = cross_val_predict(model, x, y, cv=cv)
        mae = float(mean_absolute_error(y, preds))
        rmse = float(root_mean_squared_error(y, preds))
        r2 = float(r2_score(y, preds))
        if mae < best_mae:
            best_mae = mae
            best_name = name
            best_metrics = {"mae": round(mae, 4), "rmse": round(rmse, 4), "r2": round(r2, 4)}

    return MLTaskReport(
        task_name="effort_estimation",
        status="TRAINED_AND_EVALUATED",
        sample_count=len(records),
        best_model=best_name,
        metrics=best_metrics,
        message="Evaluated with K-Fold cross-validation.",
    )


def evaluate_classification_task(
    task_name: str,
    records: list[dict[str, float]],
    *,
    feature_keys: list[str],
    label_key: str,
) -> MLTaskReport:
    """Train and evaluate binary risk or defect classification models without fabricated scores."""
    if len(records) < MIN_TRAINING_SAMPLES:
        return MLTaskReport(
            task_name=task_name,
            status="INSUFFICIENT_DATA",
            sample_count=len(records),
            best_model=None,
            metrics={},
            message=f"Need at least {MIN_TRAINING_SAMPLES} labeled records; received {len(records)}.",
        )
    if importlib.util.find_spec("sklearn") is None:
        return MLTaskReport(
            task_name=task_name,
            status="DEPENDENCY_MISSING",
            sample_count=len(records),
            best_model=None,
            metrics={},
            message="scikit-learn is not installed in the current environment.",
        )

    import numpy as np
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
    from sklearn.model_selection import StratifiedKFold, cross_val_predict

    x = np.array([[r[k] for k in feature_keys] for r in records], dtype=float)
    y = np.array([int(r[label_key]) for r in records], dtype=int)
    if len(set(y.tolist())) < 2:
        return MLTaskReport(
            task_name=task_name,
            status="INSUFFICIENT_DATA",
            sample_count=len(records),
            best_model=None,
            metrics={},
            message="At least two target classes are required for classification.",
        )

    min_class = min(int((y == 0).sum()), int((y == 1).sum()))
    splits = max(2, min(5, min_class))
    cv = StratifiedKFold(n_splits=splits, shuffle=True, random_state=42)
    candidates: dict[str, Any] = {
        "logistic_regression": LogisticRegression(max_iter=500),
        "random_forest": RandomForestClassifier(n_estimators=50, random_state=42),
    }
    best_name = ""
    best_f1 = -1.0
    best_metrics: dict[str, float] = {}
    for name, model in candidates.items():
        preds = cross_val_predict(model, x, y, cv=cv)
        f1 = float(f1_score(y, preds, zero_division=0))
        if f1 > best_f1:
            best_f1 = f1
            best_name = name
            best_metrics = {
                "accuracy": round(float(accuracy_score(y, preds)), 4),
                "precision": round(float(precision_score(y, preds, zero_division=0)), 4),
                "recall": round(float(recall_score(y, preds, zero_division=0)), 4),
                "f1": round(f1, 4),
            }

    return MLTaskReport(
        task_name=task_name,
        status="TRAINED_AND_EVALUATED",
        sample_count=len(records),
        best_model=best_name,
        metrics=best_metrics,
        message="Evaluated with Stratified K-Fold cross-validation.",
    )
