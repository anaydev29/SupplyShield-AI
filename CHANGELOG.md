# Changelog

All notable changes to **SupplyShield AI** are documented in this file.  
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/).

## [0.1.0] — 2026-12-22

First public open-source release of **SupplyShield AI** — a zero-mandatory-cost, local-first Agentic AI platform for perishable food supply-chain monitoring, spoilage-risk assessment, warehouse/buyer matching, route optimization, and human-approved food rescue coordination.

### Added
- **Governance & Community (Stage 2):** Apache-2.0 `LICENSE`, `NOTICE`, `CONTRIBUTING.md` (assignment-before-code policy), `CODE_OF_CONDUCT.md`, `SECURITY.md`, `AUTHORS.md`, issue/PR templates, `CODEOWNERS`, `docs/COMMIT_CONVENTIONS.md`, `docs/LICENSES.md`, `docs/ARCHITECTURE.md`, `docs/STARTER_ISSUES.md`, and 3 UI/concept visuals in `docs/assets/`.
- **Core Infrastructure & Database (Stage 3):** `docker-compose.yml` (`postgres` PostGIS 16, `valkey` BSD-3, `mosquitto`, `mailpit`, `backend` + optional `--profile ai` / `--profile geo`), non-root Python 3.10 Dockerfile, structured JSON logging, domain error handlers, 22 SQLAlchemy 2.0 models (SQLite-portable locally + PostGIS `GEOGRAPHY(Point, 4326)` GiST indexes on PostgreSQL), Alembic migration `0001`, and idempotent Bihar → Patna `synthetic_demo` seed script.
- **Auth, RBAC & Tenancy Isolation (Stage 4):** Argon2id password hashing (`argon2-cffi`), JWT access/refresh tokens (`PyJWT`), role guards (`require_roles`), strict `assert_same_organization` isolation, `/api/v1/auth`, `/api/v1/organizations`, `/api/v1/users`, and append-only audit logging.
- **Shipments, Cold-Chain Alerts, WebSockets & IoT Simulator (Stage 5):** Explicit shipment lifecycle FSM, product catalog, telemetry ingestion with cold-chain anomaly detection, JWT-authenticated org-scoped `/ws/shipments/live` WebSocket hub, and reproducible Bihar → Patna simulator (`jsonl | http | mqtt`).
- **Spoilage-Risk ML Baseline (Stage 6):** Seeded synthetic dataset generator, `Ridge` vs `XGBRegressor` training & evaluation script (`xgb-synthetic-v0.1` vs `heuristic-v0.1` fallback), `docs/ML_MODEL_CARD.md`, `/api/v1/risk/preview`, and `/api/v1/shipments/{id}/risk/score` + `/history`. Hard-locked `is_safety_guarantee=false`.
- **Grounded Matching & External Adapters (Stage 7):** Portable Haversine/road math, cached Open-Meteo weather adapter (CC-BY 4.0 non-commercial attribution + offline fixture), self-hosted OSRM route comparison adapter (+ offline fallback), PostGIS/radius warehouse cold-storage discovery, and deterministic split-buyer matching reporting honest `unmatched_kg`.
- **LangGraph Multi-Agent Orchestrator (Stage 8):** Typed `ShipmentRescueState`, mock-first `NarrativeLLMProvider` (+ optional local Ollama), anti-hallucination grounding validator, 6 core MVP agent nodes, `StateGraph` with `interrupt_before=["human_approval"]` checkpointing, and `/api/v1/rescue-cases` + `/run-agent`.
- **HITL Approval, Notifications, Verification & Audit API (Stage 9):** Dry-run / Mailpit SMTP / optional Telegram Bot API dispatcher, `/approve` (RBAC `ops_admin` only), `/verify` (closes only when `quality_passed=true`, escalates otherwise), and org-scoped `/api/v1/audit-logs`.
- **Next.js 15 Command Center Frontend (Stage 10):** 6 App Router pages (`/` Command Center, `/rescue-planner`, `/warehouses`, `/agents`, `/audit`, `/login`), MapLibre GL JS + OpenFreeMap vector map (no API key), SVG temp sparkline, split-buyer table, interactive HITL approval card, and `DEMO DATA` / risk pill badges.
- **Local RAG, Custom MCP Tools & Observability Hook (Stage 11):** Reference post-harvest guides (tomato, potato, leafy greens), heading-aware Markdown chunker, offline TF-IDF cosine retriever with citations & FSSAI/FAO disclaimers, 6-tool MCP registry (`FastMCP`-optional wrapper), MIT Langfuse no-op hook, `/api/v1/knowledge/search`, and `/api/v1/mcp/tools`.

### Verification (`v0.1.0`)
- Backend, ML, RAG, MCP, simulator, and E2E tests: **82 passed** (`pytest`)
- Frontend TypeScript & production build: **0 errors, 9/9 static routes built** (`tsc --noEmit && next build`)

### Known Limitations & Honest Disclaimers
- ML spoilage-risk outputs use **synthetic/literature-informed data** and estimate *relative quality risk only* — they do **not** establish microbiological food safety.
- Default seeded warehouses, buyers, prices, and simulator telemetry are **synthetic demo records**.
- External free tiers carry verified limits (Open-Meteo non-commercial CC-BY 4.0; OSRM/Nominatim public demos restricted; Gemini free tier may use inputs for product improvement). See `docs/LICENSES.md`.
