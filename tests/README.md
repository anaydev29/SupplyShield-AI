# `tests` — Automated Test Suite (`82` passing tests)

Covers backend health, domain exceptions, 22 SQLAlchemy models, Alembic `upgrade → downgrade → upgrade`, seed idempotency, Argon2id hashing, JWT validation, RBAC guards, strict cross-org isolation, shipment FSM, cold-chain anomaly detection, WebSocket streaming, MQTT simulator, ML dataset/training/fallback, geospatial/weather/OSRM adapters, split-buyer matching, grounding validator, LangGraph HITL pause/resume, notifications, end-to-end approval→verify→close→audit, local RAG, and custom MCP tools.

## Run
```bash
python -m pytest -v
```
