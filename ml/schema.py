"""Shared feature schema, product profiles, and risk level helpers."""

from dataclasses import dataclass

FEATURE_NAMES: tuple[str, ...] = (
    "product_code",
    "temp_mean_c",
    "temp_max_c",
    "temp_excess_deg_hrs",
    "humidity_mean_pct",
    "humidity_deviation_pct",
    "travel_hours",
    "delay_hours",
    "harvest_age_hours",
    "reefer_fault",
    "initial_grade_score",
)


@dataclass(frozen=True)
class ProductRiskProfile:
    name: str
    code: int
    temp_min_c: float
    temp_max_c: float
    humidity_min_pct: float
    humidity_max_pct: float
    shelf_life_hours: float
    heat_sensitivity: float  # Higher = faster quality decline per excess degree-hour


PRODUCT_PROFILES: dict[str, ProductRiskProfile] = {
    "tomato": ProductRiskProfile(
        name="Tomato",
        code=0,
        temp_min_c=10.0,
        temp_max_c=13.0,
        humidity_min_pct=85.0,
        humidity_max_pct=95.0,
        shelf_life_hours=168.0,
        heat_sensitivity=0.85,
    ),
    "potato": ProductRiskProfile(
        name="Potato",
        code=1,
        temp_min_c=7.0,
        temp_max_c=10.0,
        humidity_min_pct=85.0,
        humidity_max_pct=95.0,
        shelf_life_hours=720.0,
        heat_sensitivity=0.32,
    ),
    "leafy greens": ProductRiskProfile(
        name="Leafy Greens",
        code=2,
        temp_min_c=0.0,
        temp_max_c=4.0,
        humidity_min_pct=90.0,
        humidity_max_pct=98.0,
        shelf_life_hours=72.0,
        heat_sensitivity=1.45,
    ),
}

GRADE_SCORES: dict[str, float] = {"A": 1.0, "B": 0.78, "C": 0.55}


def resolve_product_profile(product_name: str) -> ProductRiskProfile:
    """Resolve profile case-insensitively with conservative tomato fallback."""
    key = product_name.strip().lower()
    if key in PRODUCT_PROFILES:
        return PRODUCT_PROFILES[key]
    for profile_key, profile in PRODUCT_PROFILES.items():
        if profile_key in key or key in profile_key:
            return profile
    return PRODUCT_PROFILES["tomato"]


def score_to_risk_level(score: float) -> str:
    """Map numeric risk score [0, 100] to discrete level."""
    if score >= 80.0:
        return "critical"
    if score >= 60.0:
        return "high"
    if score >= 35.0:
        return "medium"
    return "low"
