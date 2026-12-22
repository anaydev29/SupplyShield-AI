"""Reproducible synthetic dataset generator for spoilage-risk model experiments.

All generated records are synthetic, literature-informed approximations created
strictly for pipeline validation and local demonstrations until real labeled
partner datasets are available.
"""

import numpy as np
import pandas as pd

from ml.heuristic import compute_heuristic_risk
from ml.schema import FEATURE_NAMES, PRODUCT_PROFILES


def generate_synthetic_spoilage_dataset(
    *,
    n_samples: int = 2400,
    seed: int = 42,
) -> pd.DataFrame:
    """Create a deterministic tabular dataset with features and risk target [0, 100]."""
    if n_samples < 50:
        raise ValueError("n_samples must be >= 50")

    rng = np.random.default_rng(seed)
    profiles = list(PRODUCT_PROFILES.values())
    rows: list[dict[str, float]] = []

    for _ in range(n_samples):
        profile = profiles[int(rng.integers(0, len(profiles)))]
        scenario = rng.choice(["normal", "drift", "fault", "delay"], p=[0.35, 0.25, 0.2, 0.2])

        travel_h = float(rng.uniform(2.0, 22.0))
        harvest_age_h = float(rng.uniform(4.0, min(96.0, profile.shelf_life_hours * 0.6)))
        grade_score = float(rng.choice([1.0, 0.78, 0.55], p=[0.65, 0.25, 0.10]))

        if scenario == "normal":
            temp_mean = float(rng.uniform(profile.temp_min_c, profile.temp_max_c))
            temp_max = temp_mean + float(rng.uniform(0.0, 1.2))
            delay_h = float(rng.uniform(0.0, 1.0))
            fault = 0.0
            hum_mean = float(rng.uniform(profile.humidity_min_pct, profile.humidity_max_pct))
        elif scenario == "drift":
            temp_mean = profile.temp_max_c + float(rng.uniform(1.0, 5.5))
            temp_max = temp_mean + float(rng.uniform(0.5, 3.0))
            delay_h = float(rng.uniform(0.5, 4.0))
            fault = 0.0
            hum_mean = profile.humidity_min_pct - float(rng.uniform(2.0, 15.0))
        elif scenario == "fault":
            temp_mean = profile.temp_max_c + float(rng.uniform(3.0, 12.0))
            temp_max = temp_mean + float(rng.uniform(1.5, 6.0))
            delay_h = float(rng.uniform(1.0, 12.0))
            fault = 1.0
            hum_mean = profile.humidity_min_pct - float(rng.uniform(8.0, 28.0))
        else:  # delay
            temp_mean = profile.temp_max_c + float(rng.uniform(0.0, 3.0))
            temp_max = temp_mean + float(rng.uniform(0.5, 2.5))
            delay_h = float(rng.uniform(4.0, 18.0))
            fault = float(rng.choice([0.0, 1.0], p=[0.85, 0.15]))
            hum_mean = float(rng.uniform(profile.humidity_min_pct - 6.0, profile.humidity_max_pct))

        hum_mean = float(np.clip(hum_mean, 35.0, 99.0))
        hum_dev = max(0.0, profile.humidity_min_pct - hum_mean, hum_mean - profile.humidity_max_pct)
        excess_c = max(0.0, temp_mean - profile.temp_max_c)
        deg_hrs = excess_c * (travel_h + delay_h * 0.7)

        feat = {
            "product_code": float(profile.code),
            "temp_mean_c": round(temp_mean, 2),
            "temp_max_c": round(temp_max, 2),
            "temp_excess_deg_hrs": round(deg_hrs, 2),
            "humidity_mean_pct": round(hum_mean, 2),
            "humidity_deviation_pct": round(hum_dev, 2),
            "travel_hours": round(travel_h, 2),
            "delay_hours": round(delay_h, 2),
            "harvest_age_hours": round(harvest_age_h, 2),
            "reefer_fault": fault,
            "initial_grade_score": grade_score,
        }

        base_out = compute_heuristic_risk(feat)
        # Add mild nonlinear interaction + measurement noise so ML learns more than trivial copy.
        interaction = 0.08 * feat["temp_excess_deg_hrs"] * (1.0 if delay_h > 4.0 else 0.0)
        noise = float(rng.normal(0.0, 3.2))
        target = float(np.clip(float(base_out["risk_score"]) + interaction + noise, 0.0, 100.0))

        row = {name: feat[name] for name in FEATURE_NAMES}
        row["target_risk_score"] = round(target, 2)
        row["target_high_risk"] = 1.0 if target >= 60.0 else 0.0
        rows.append(row)

    return pd.DataFrame(rows)
