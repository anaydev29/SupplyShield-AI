<div align="center">

# SupplyShield AI

**An open-source, local-first Agentic AI platform for perishable food supply-chain monitoring, spoilage-risk assessment, warehouse & buyer matching, route optimization, and human-approved food rescue coordination.**

[![License](https://img.shields.io/badge/License-Apache--2.0-0f766e.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-v0.1.0--scaffold-amber.svg)](#roadmap)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776ab.svg)](backend/README.md)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-10b981.svg)](CONTRIBUTING.md)
[![Conventional Commits](https://img.shields.io/badge/Conventional%20Commits-1.0.0-fe5196.svg)](docs/COMMIT_CONVENTIONS.md)

[Architecture](docs/ARCHITECTURE.md) · [Tech Stack & Licenses](docs/LICENSES.md) · [Starter Issues](docs/STARTER_ISSUES.md) · [Contributing](CONTRIBUTING.md) · [Commit Conventions](docs/COMMIT_CONVENTIONS.md)

</div>

![SupplyShield AI 5-stage concept overview](docs/assets/concept-overview.jpg)

> **Status:** Early Development (`v0.1.0` repository scaffolding complete — Docker Compose core stack, backend API, ML risk model, LangGraph agents, and Next.js dashboard are being implemented incrementally).  
> **Safety Disclaimer:** ML spoilage-risk scores indicate *relative quality-degradation risk* only and **do not** establish microbiological food safety or replace certified food-safety inspections.  
> **Demo Data Notice:** Mockups and default simulator records are **synthetic demo data** and visibly labeled in the UI.

---

## Why SupplyShield AI?

Normal tracking software tells you:
> *"Your shipment is delayed."*

SupplyShield AI coordinates specialized AI agents and deterministic optimization tools to tell you:
> *"Shipment SHP-1042 (5,000 kg tomatoes) has a 9.5h delay and a cargo temperature spike to 18.5°C. Relative quality risk is elevated. Here are three grounded rescue options with distances, verified capacity/demand status, and estimated costs. Please approve, modify, or reject one."*

### Core Engineering Principles
- **Zero mandatory cost & local-first:** Runs locally with Docker Compose (`Core` profile requires no paid APIs or cloud services).
- **Deterministic math, orchestrating LLM:** `scikit-learn`/`XGBoost`, `PostGIS`, `OSRM`/`Valhalla`, and `OR-Tools` compute grounded facts; the LLM never invents capacities, prices, buyer commitments, or routes.
- **Human-in-the-loop approval:** No reservation, buyer dispatch, or external notification executes without authorized approval via a persisted LangGraph `interrupt()` checkpoint.
- **Data provenance & tenant isolation:** Every record carries `organization_id` and `data_source` (`real_partner`, `real_api`, `iot_device`, `synthetic_demo`).

---

## Visual Concept Previews

### Rescue Command Center *(Conceptual Mockup · Synthetic Data)*
![SupplyShield AI Command Center mockup](docs/assets/command-center-mockup.jpg)

### Warehouse, Buyer & Route Rescue Planner *(Illustrative Mockup · Synthetic Data)*
![SupplyShield AI Rescue Planner mockup](docs/assets/rescue-planner-mockup.jpg)

---

## Architecture Overview

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the complete editable Mermaid diagrams (system layers, LangGraph workflow, rescue sequence diagram, ER diagram, and Docker Compose topology).

### MVP Scope (6 Core Agents + Supervisor)
| # | Role | Responsibility |
| :---: | :--- | :--- |
| 0 | **Master Supervisor** | LangGraph routing, retries, checkpoints, and HITL pause/resume |
| 1 | **Shipment & IoT Monitoring** | GPS, ETA, temp/humidity telemetry ingestion via MQTT |
| 2 | **Spoilage Risk Prediction** | Tabular ML risk score + feature drivers (`scikit-learn` / `XGBoost`) |
| 3 | **Warehouse Discovery** | Temp-compatible cold storage radius search (`PostGIS`) |
| 4 | **Buyer Discovery & Matching** | Split-order redistribution matching (`SQL` + optional embeddings) |
| 5 | **Route Optimization** | Original vs bypass vs hub-and-spoke routes (`OSRM`/`Valhalla` + `OR-Tools`) |
| 6 | **Rescue Planning & Verification** | Ranked recommendations, grounding check, approvals, and audit logs |

Agents 7–18 from the long-term vision (weather, traffic, forecasting, computer vision triage, FSSAI RAG research, multi-channel automation, and offline audit/learning) are structured as incremental expansion slots.

---

## Repository Structure

```text
SupplyShield-AI/
├── apps/web/              # Next.js + TypeScript + MapLibre frontend
├── backend/               # FastAPI, SQLAlchemy, Alembic, RBAC, REST/WS
├── agents/                # LangGraph supervisor, 6 core agents, FastMCP tools
├── ml/                    # Synthetic dataset generator, spoilage models, eval
├── rag/                   # Document ingestion, Qdrant/pgvector RAG
├── simulators/            # Python MQTT GPS & reefer fault-injection simulator
├── integrations/          # Open-Meteo, Agmarknet, OSRM, Mailpit, Telegram
├── tests/                 # Unit, integration, agent-eval, and E2E tests
└── docs/                  # Architecture, licenses, commit guide, starter issues, assets
```

---

## Tech Stack (Zero-Cost Core)

Full verified licenses, API limits, and free alternatives are documented in [docs/LICENSES.md](docs/LICENSES.md).

- **Backend & DB:** Python 3.10+, FastAPI, SQLAlchemy 2.0, Alembic, PostgreSQL 16 + PostGIS, Valkey (BSD-3), Celery
- **Frontend:** Next.js, React, TypeScript, Tailwind CSS, shadcn/ui, MapLibre GL JS + OpenFreeMap, Recharts, React Flow
- **Agentic AI & ML:** LangGraph, LangChain Core, FastMCP, Ollama (local default) + mock fallback, `scikit-learn`, XGBoost, BGE embeddings
- **Geospatial & IoT:** OpenStreetMap, self-hosted OSRM/Valhalla, Google OR-Tools, Eclipse Mosquitto (MQTT)
- **Notifications & Observability:** Mailpit (local SMTP), optional Telegram Bot API, optional self-hosted Langfuse (MIT core)

---

## Quick Start

### Option A — Local Python (Zero Docker Required for Backend Tests)
```bash
git clone https://github.com/rajshekharbind/SupplyShield-AI.git
cd SupplyShield-AI
cp .env.example .env
pip install "./backend[dev]"
alembic -c backend/alembic.ini upgrade head
PYTHONPATH=backend python -m app.db.seed
pytest
uvicorn app.main:app --app-dir backend --reload --port 8000
```
Open `http://127.0.0.1:8000/docs` for interactive OpenAPI docs.

### Option B — Docker Compose (PostgreSQL 16 + PostGIS + Valkey + Mosquitto + Mailpit)
```bash
docker compose up -d
# Optional profiles:
# docker compose --profile ai up -d    # Adds Ollama + Qdrant
# docker compose --profile geo up -d   # Adds self-hosted OSRM (needs data/osrm/region.osrm)
```

---

## Roadmap

- [x] **v0.1.0-scaffold** — Architecture blueprint, license, governance, GitHub templates, CI stub, docs, and monorepo skeleton
- [ ] **v0.1.0 Core Platform** — Docker Compose stack, PostgreSQL/PostGIS schema, FastAPI auth/RBAC, shipment CRUD, MQTT simulator
- [ ] **v0.2.0 Monitoring & ML** — Spoilage-risk baseline model, evaluation metrics, cold-chain alert pipeline
- [ ] **v0.3.0 Agentic Rescue** — LangGraph 6-agent workflow, Postgres checkpoints, HITL approval, Next.js Command Center
- [ ] **v1.0.0 Full Rescue Network** — FastMCP servers, FSSAI RAG, Langfuse observability, CV defect triage, community plugins

---

## Contributing

We welcome developers, students, researchers, and designers!  
**Important policy:** Please request **issue assignment** before starting implementation.

1. Read [CONTRIBUTING.md](CONTRIBUTING.md), [COMMIT_CONVENTIONS.md](docs/COMMIT_CONVENTIONS.md), and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
2. Browse starter tasks in [docs/STARTER_ISSUES.md](docs/STARTER_ISSUES.md).
3. Comment on an issue to request assignment, wait for maintainer confirmation, then submit a focused PR with tests.

---

## License & Security

- Licensed under the [Apache License 2.0](LICENSE). See [NOTICE](NOTICE) and [docs/LICENSES.md](docs/LICENSES.md).
- To report security vulnerabilities privately, follow [SECURITY.md](SECURITY.md).
