# Curated Starter Issues (`v0.1.0` Launch)

Copy these issues into GitHub Issues once the repository is published. Remember: contributors request **assignment** before starting work.

1. **[docs] Verify local setup instructions on Linux, macOS, and Windows**
   - Labels: `good first issue`, `documentation`
   - Acceptance criteria: Steps tested end-to-end; OS-specific notes added to `README.md`; no broken links.
2. **[backend] Add Pydantic validation and tests for shipment status transitions**
   - Labels: `good first issue`, `backend`, `testing`
   - Acceptance criteria: Valid/invalid transitions enforced (e.g., cannot jump from `draft` to `delivered`); pytest covers edge cases.
3. **[testing] Add unit tests for MQTT temperature-excursion fault simulator**
   - Labels: `good first issue`, `testing`
   - Acceptance criteria: Tests cover normal transit, gradual drift, sudden reefer fault, and payload schema.
4. **[frontend] Build reusable `DemoDataBadge` and `RiskScorePill` components**
   - Labels: `good first issue`, `frontend`
   - Acceptance criteria: Accessible contrast, `DEMO` disclaimer tooltip, Low/Medium/High states, clean Tailwind styling.
5. **[backend] Implement organization-scoped RBAC dependency guards + isolation tests**
   - Labels: `backend`, `security`
   - Acceptance criteria: Users in Org A cannot read/mutate Org B shipments, warehouses, or rescue cases; negative tests pass.
6. **[database] Add Alembic migration with PostGIS `GEOGRAPHY(Point, 4326)` GiST indexes**
   - Labels: `database`, `backend`
   - Acceptance criteria: Upgrade & downgrade migrations pass cleanly; spatial radius query verified with sample Bihar coordinates.
7. **[backend] Implement cached Open-Meteo adapter with offline fixture fallback**
   - Labels: `backend`, `enhancement`
   - Acceptance criteria: `WEATHER_MODE=fixture` works offline; `live` caches responses and attributes CC-BY 4.0 non-commercial terms.
8. **[machine-learning] Build reproducible synthetic spoilage dataset generator**
   - Labels: `machine-learning`, `documentation`
   - Acceptance criteria: Fixed random seed, realistic tomato/potato/greens temp curves, explicit disclaimer that data is synthetic.
9. **[agentic-ai] Implement `ShipmentState` Postgres checkpointing and `interrupt()` tests**
   - Labels: `agentic-ai`, `testing`
   - Acceptance criteria: Graph pauses at approval node, survives restart, and resumes correctly on approve/reject.
10. **[agentic-ai] Add grounding validator checking LLM narrative against tool JSON**
    - Labels: `agentic-ai`, `security`
    - Acceptance criteria: Flags any fabricated warehouse ID, capacity, distance, or price not present in upstream `Facts JSON`.
11. **[frontend] Render MapLibre corridor map with OpenFreeMap tiles and route overlay**
    - Labels: `frontend`, `enhancement`
    - Acceptance criteria: No API key required; displays delayed route, alternative route, truck marker, and cold storage pins.
12. **[security] Enable strict blocking CI checks once backend & frontend packages land**
    - Labels: `security`, `testing`
    - Acceptance criteria: Remove temporary `|| true` guards in `.github/workflows/ci.yml` once real packages exist; green PR check.
