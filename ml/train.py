"""Training and evaluation pipeline comparing Ridge baseline vs XGBoost regressor."""

import json
from pathlib import Path
from typing import Any

import joblib
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBRegressor

from ml.dataset_generator import generate_synthetic_spoilage_dataset
from ml.schema import FEATURE_NAMES

DEFAULT_ARTIFACTS_DIR = Path("ml/artifacts")
DEFAULT_MODEL_PATH = DEFAULT_ARTIFACTS_DIR / "spoilage_model.joblib"
DEFAULT_METRICS_PATH = DEFAULT_ARTIFACTS_DIR / "spoilage_metrics.json"


def _evaluate_predictions(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    y_high_risk: np.ndarray,
) -> dict[str, float]:
    clipped = np.clip(y_pred, 0.0, 100.0)
    rmse = float(np.sqrt(mean_squared_error(y_true, clipped)))
    auroc = (
        float(roc_auc_score(y_high_risk, clipped))
        if len(np.unique(y_high_risk)) > 1
        else 0.0
    )
    return {
        "mae": round(float(mean_absolute_error(y_true, clipped)), 3),
        "rmse": round(rmse, 3),
        "r2": round(float(r2_score(y_true, clipped)), 4),
        "high_risk_auroc": round(auroc, 4),
    }


def train_and_evaluate(
    *,
    n_samples: int = 2400,
    seed: int = 42,
    output_dir: Path = DEFAULT_ARTIFACTS_DIR,
) -> dict[str, Any]:
    """Train baseline Ridge and XGBoost models on synthetic data and persist artifacts."""
    df = generate_synthetic_spoilage_dataset(n_samples=n_samples, seed=seed)
    X = df[list(FEATURE_NAMES)].to_numpy(dtype=float)
    y = df["target_risk_score"].to_numpy(dtype=float)
    y_cls = df["target_high_risk"].to_numpy(dtype=float)

    X_train, X_test, y_train, y_test, _, cls_test = train_test_split(
        X, y, y_cls, test_size=0.2, random_state=seed
    )

    ridge_model = make_pipeline(StandardScaler(), Ridge(alpha=1.0))
    ridge_model.fit(X_train, y_train)
    ridge_metrics = _evaluate_predictions(y_test, ridge_model.predict(X_test), cls_test)

    xgb_model = XGBRegressor(
        n_estimators=160,
        max_depth=4,
        learning_rate=0.06,
        subsample=0.85,
        colsample_bytree=0.85,
        random_state=seed,
        n_jobs=2,
    )
    xgb_model.fit(X_train, y_train)
    xgb_metrics = _evaluate_predictions(y_test, xgb_model.predict(X_test), cls_test)

    use_xgb = xgb_metrics["rmse"] <= ridge_metrics["rmse"]
    winner_name = "xgb-synthetic-v0.1" if use_xgb else "ridge-synthetic-v0.1"
    winner_model = xgb_model if use_xgb else ridge_model

    output_dir.mkdir(parents=True, exist_ok=True)
    model_path = output_dir / "spoilage_model.joblib"
    metrics_path = output_dir / "spoilage_metrics.json"

    joblib.dump(
        {
            "model": winner_model,
            "model_version": winner_name,
            "feature_names": list(FEATURE_NAMES),
            "data_source": "synthetic_demo",
            "is_safety_guarantee": False,
        },
        model_path,
    )

    report: dict[str, Any] = {
        "selected_model": winner_name,
        "dataset_type": "synthetic_demo",
        "n_samples": n_samples,
        "train_samples": int(len(X_train)),
        "test_samples": int(len(X_test)),
        "seed": seed,
        "models": {
            "ridge_baseline": ridge_metrics,
            "xgboost_regressor": xgb_metrics,
        },
        "disclaimer": (
            "Metrics reflect fit to the synthetic/literature-informed dataset ONLY. "
            "Field validation on real partner data is required before operational reliance."
        ),
    }
    metrics_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def main() -> None:
    report = train_and_evaluate()
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
