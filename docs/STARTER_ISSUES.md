# Curated Open Issues for Contributors (`v0.2.0` Roadmap)

All `v0.1.0` foundation items (auth/RBAC, shipment FSM, ML baseline, Open-Meteo adapter, Next.js UI, `DemoDataBadge`, `RiskScorePill`, local RAG, and 6 MCP tools) are already implemented.  
Post these **12 genuinely open `v0.2.0` issues** on GitHub. Contributors must request **issue assignment** before starting implementation.

1. **[docs] Verify local setup & Docker Compose on Windows, Linux, and macOS**
   - Labels: `good first issue`, `documentation`
   - Acceptance criteria: Test Python/SQLite quickstart + `docker compose up -d`; document any OS-specific troubleshooting notes in `README.md`.

2. **[frontend] Wire live FastAPI shipments & risk APIs into Command Center (`/`)**
   - Labels: `frontend`, `enhancement`, `help wanted`
   - Acceptance criteria: When a valid JWT is stored in `localStorage`, fetch `/api/v1/shipments` and `/api/v1/shipments/{id}/risk/history`; fall back gracefully to `DEMO DATA` mode with clear banner when signed out.

3. **[frontend] Connect `/rescue-planner` and `/audit` pages to live backend endpoints**
   - Labels: `frontend`, `enhancement`
   - Acceptance criteria: Fetch `/api/v1/buyers/match`, `/api/v1/routes/compare`, and `/api/v1/audit-logs` when authenticated; keep honest `DEMO DATA` indicators for synthetic records.

4. **[frontend] Wire live WebSocket telemetry updates (`/ws/shipments/live`)**
   - Labels: `frontend`, `backend`, `enhancement`
   - Acceptance criteria: Subscribe with JWT token, update selected shipment marker & temperature sparkline in real time, and reconnect cleanly on transient disconnect.

5. **[agentic-ai] Add PostgreSQL LangGraph checkpointer (`langgraph-checkpoint-postgres`)**
   - Labels: `agentic-ai`, `database`, `help wanted`
   - Acceptance criteria: Swap `MemorySaver` for persistent Postgres checkpointer when running against PostgreSQL while keeping `MemorySaver` fallback for SQLite/unit tests.

6. **[rag] Add optional `Qdrant` vector-store retriever backend (`--profile ai`)**
   - Labels: `agentic-ai`, `enhancement`
   - Acceptance criteria: Support `RAG_BACKEND=qdrant` with local BGE embeddings (`sentence-transformers`) while keeping `local_lexical_tfidf` as the zero-cost default.

7. **[backend] Add Google OR-Tools multi-stop VRP solver for split-buyer routes**
   - Labels: `backend`, `enhancement`, `help wanted`
   - Acceptance criteria: Given warehouse/farm origin and 2+ buyer drops with quantities, compute capacity-constrained delivery order; include unit tests comparing vs naive ordering.

8. **[backend] Add Agmarknet (`data.gov.in`) cached mandi price adapter**
   - Labels: `backend`, `enhancement`
   - Acceptance criteria: Fetch daily wholesale min/max/modal prices using `DATA_GOV_IN_API_KEY` (resource `9ef84268-d588-465a-a308-a864a43d0070`) with TTL cache and offline CSV/fixture fallback.

9. **[testing] Add Playwright E2E tests for all 6 frontend routes & Dark/Light toggle**
   - Labels: `good first issue`, `testing`, `frontend`
   - Acceptance criteria: Verify `/`, `/rescue-planner`, `/warehouses`, `/agents`, `/audit`, `/login` render with zero console errors, test `chilled` filter, and confirm Light/Dark toggle persists across reload.

10. **[testing] Add unit tests for `simulators/cli.py` and MQTT mock publish path**
    - Labels: `good first issue`, `testing`
    - Acceptance criteria: Mock `paho.mqtt.publish.single` and `urllib.request.urlopen`; verify `--mode jsonl`, `--mode http`, and `--mode mqtt` error handling.

11. **[machine-learning] Add probability calibration & feature-importance export to `ml/train.py`**
    - Labels: `machine-learning`, `enhancement`
    - Acceptance criteria: Export feature importance rankings and residual plots/summary stats into `ml/artifacts/`; update `docs/ML_MODEL_CARD.md` with honest synthetic-data caveats.

12. **[security] Add automated rate-limiting middleware on `/api/v1/auth/*` endpoints**
    - Labels: `security`, `backend`
    - Acceptance criteria: Protect `/auth/login` and `/auth/register` against brute-force bursts using Valkey/in-memory sliding window with clear `429` error responses and tests.
