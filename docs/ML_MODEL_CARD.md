# Spoilage-Risk Model Card (`v0.1` Synthetic Baseline)

## Overview
- **Purpose:** Estimate *relative quality-degradation risk* (`0–100`) and approximate remaining handling window for perishable shipments (tomatoes, potatoes, leafy greens).
- **Models Compared:** Standardized `Ridge` linear baseline vs `XGBRegressor`.
- **Fallback:** Transparent `heuristic-v0.1` scorer runs automatically when no `.joblib` artifact is present.

## Data Provenance & Honest Limitations
- **Training Data:** 100% **synthetic, literature-informed data** (`ml/dataset_generator.py`, fixed seed `42`).
- **Evaluation Caveat:** Metrics (`MAE`, `RMSE`, `R²`, `high_risk_auroc`) measure fit to the synthetic distribution — **NOT** real-world accuracy across Indian agricultural supply chains.
- **No Safety Guarantee:** Predictions **NEVER** establish microbiological food safety or replace certified physical inspections (`is_safety_guarantee` is hard-locked to `false`).

## Features (`FEATURE_NAMES`)
- `product_code`, `temp_mean_c`, `temp_max_c`, `temp_excess_deg_hrs`
- `humidity_mean_pct`, `humidity_deviation_pct`
- `travel_hours`, `delay_hours`, `harvest_age_hours`
- `reefer_fault`, `initial_grade_score`

## Synthetic Benchmark Results (`n=2400`, 80/20 split, `seed=42`)

| Model | MAE | RMSE | R² | High-Risk AUROC (≥60) |
| :--- | :---: | :---: | :---: | :---: |
| `ridge_baseline` | 14.043 | 17.569 | 0.7312 | 0.9372 |
| `xgb-synthetic-v0.1` *(selected)* | 3.144 | 4.168 | 0.9849 | 0.9971 |

> *These numbers measure fit to the synthetic dataset only (where target noise σ ≈ 3.2). They do NOT predict real-world field accuracy.*

## Intended Next Steps (Post-MVP)
1. Collect properly labeled real-world transit & inspection datasets with partner organizations.
2. Validate calibration and false-negative rates independently by commodity and season.
3. Track experiments offline via MLflow / DVC before replacing any baseline model.
