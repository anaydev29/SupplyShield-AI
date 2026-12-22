# `ml` — Spoilage-Risk Prediction Baseline

Implemented **Stage 6**:
- `schema.py` — Feature schema & tomato / potato / leafy greens profiles
- `heuristic.py` — Transparent explainable baseline & fallback scorer
- `dataset_generator.py` — Seeded synthetic data generator (`n=2400`, `seed=42`)
- `train.py` — Compares `Ridge` vs `XGBRegressor`, persists `.joblib` + metrics JSON under `ml/artifacts/`
- `predictor.py` — Loads trained artifact or falls back safely to `heuristic-v0.1`

See [docs/ML_MODEL_CARD.md](../docs/ML_MODEL_CARD.md) for synthetic benchmark metrics and caveats.

## Run Training
```bash
python -m ml.train
```

> **Disclaimer:** Predictions estimate *relative quality-degradation risk* only and do **not** establish microbiological food safety.
