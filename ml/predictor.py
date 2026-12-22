"""Inference wrapper with trained-artifact loading and safe heuristic fallback."""

from functools import lru_cache
from pathlib import Path
from typing import Any

import joblib
import numpy as np

from ml.heuristic import SAFETY_NOTICE, compute_heuristic_risk
from ml.schema import FEATURE_NAMES, score_to_risk_level
from ml.train import DEFAULT_MODEL_PATH


@lru_cache(maxsize=4)
def _load_bundle(model_path_str: str) -> dict[str, Any] | None:
    path = Path(model_path_str)
    if not path.exists():
        return None
    bundle = joblib.load(path)
    return bundle if isinstance(bundle, dict) and "model" in bundle else None


def predict_spoilage_risk(
    features: dict[str, float],
    *,
    model_path: Path = DEFAULT_MODEL_PATH,
) -> dict[str, Any]:
    """Score relative spoilage risk using trained artifact or heuristic fallback."""
    heuristic_out = compute_heuristic_risk(features)
    bundle = _load_bundle(str(model_path))
    if bundle is None:
        return heuristic_out

    model = bundle["model"]
    ordered = np.array([[float(features[name]) for name in FEATURE_NAMES]], dtype=float)
    pred = float(np.clip(model.predict(ordered)[0], 0.0, 100.0))
    risk_score = round(pred, 2)

    return {
        "risk_score": risk_score,
        "risk_level": score_to_risk_level(risk_score),
        "estimated_window_hours": heuristic_out["estimated_window_hours"],
        "model_version": str(bundle.get("model_version", "ml-v0.1")),
        "feature_contributions": heuristic_out["feature_contributions"],
        "is_safety_guarantee": False,
        "disclaimer": SAFETY_NOTICE,
    }
