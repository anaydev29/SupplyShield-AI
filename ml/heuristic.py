"""Transparent heuristic baseline for relative spoilage-risk estimation."""

from ml.schema import PRODUCT_PROFILES, ProductRiskProfile, score_to_risk_level

SAFETY_NOTICE = (
    "Relative quality-degradation risk estimate only (heuristic/synthetic baseline). "
    "Does NOT establish microbiological food safety or replace physical inspection."
)


def _profile_from_code(code: int) -> ProductRiskProfile:
    for profile in PRODUCT_PROFILES.values():
        if profile.code == code:
            return profile
    return PRODUCT_PROFILES["tomato"]


def compute_heuristic_risk(features: dict[str, float]) -> dict[str, object]:
    """Compute interpretable risk score (0-100), remaining window, and contributions."""
    profile = _profile_from_code(int(round(features["product_code"])))
    deg_hrs = max(0.0, float(features["temp_excess_deg_hrs"]))
    delay_h = max(0.0, float(features["delay_hours"]))
    travel_h = max(0.0, float(features["travel_hours"]))
    age_h = max(0.0, float(features["harvest_age_hours"]))
    hum_dev = max(0.0, float(features["humidity_deviation_pct"]))
    fault = 1.0 if float(features["reefer_fault"]) >= 0.5 else 0.0
    grade = max(0.3, min(1.0, float(features["initial_grade_score"])))

    # Weighted additive contributions capped cleanly to [0, 100].
    c_temp = min(52.0, deg_hrs * profile.heat_sensitivity * 0.95)
    c_delay = min(22.0, delay_h * (1.8 * (168.0 / profile.shelf_life_hours) ** 0.45))
    c_age = min(26.0, ((age_h + travel_h) / profile.shelf_life_hours) * 52.0)
    c_hum = min(12.0, hum_dev * 0.42)
    c_fault = 16.0 * fault
    c_grade = (1.0 - grade) * 18.0

    raw = c_temp + c_delay + c_age + c_hum + c_fault + c_grade
    risk_score = round(max(0.0, min(100.0, raw)), 2)

    decay_multiplier = 1.0 + (risk_score / 45.0)
    base_remaining = max(0.0, profile.shelf_life_hours - (age_h + travel_h + delay_h))
    remaining_hours = round(max(0.5, base_remaining / decay_multiplier), 1)

    contributions = {
        "temp_excess_deg_hrs": round(c_temp, 2),
        "delay_hours": round(c_delay, 2),
        "harvest_age_and_transit": round(c_age, 2),
        "humidity_deviation_pct": round(c_hum, 2),
        "reefer_fault": round(c_fault, 2),
        "initial_grade_penalty": round(c_grade, 2),
    }

    return {
        "risk_score": risk_score,
        "risk_level": score_to_risk_level(risk_score),
        "estimated_window_hours": remaining_hours,
        "model_version": "heuristic-v0.1",
        "feature_contributions": contributions,
        "is_safety_guarantee": False,
        "disclaimer": SAFETY_NOTICE,
    }
