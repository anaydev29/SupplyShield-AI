# Commit Message Conventions

**SupplyShield AI** follows the [Conventional Commits v1.0.0](https://www.conventionalcommits.org/) specification so our Git history stays readable, searchable, reviewable, and changelog-ready for every open-source contributor.

## Format

```text
<type>(<optional-scope>): <short imperative summary>

[optional body explaining WHY, key context, and trade-offs]

[optional footer(s), e.g., Closes #12 or BREAKING CHANGE: ...]
```

### Rules
- Keep the subject line **≤ 72 characters**.
- Use the **imperative mood** (`add`, `fix`, `update`, `remove` — not `added` or `fixing`).
- Use **lowercase** for `<type>` and `<scope>`.
- Do **not** end the subject line with a period (`.`).
- Make every commit **atomic and meaningful** — one logical change per commit. **Do not** push empty or artificially padded commits.

## Allowed Types

| Type | When to Use | Example |
| :--- | :--- | :--- |
| `feat` | New user-facing or developer feature | `feat(backend): add shipment telemetry ingestion endpoint` |
| `fix` | Bug fix | `fix(agents): guard against empty warehouse query results` |
| `docs` | Documentation, README, diagrams, policies | `docs(governance): add apache-2.0 license and notice` |
| `test` | Unit, integration, or E2E tests | `test(simulators): cover reefer fault excursion cases` |
| `refactor` | Code restructuring with no behavior change | `refactor(ml): extract spoilage feature builder` |
| `chore` | Tooling, config, ignore rules, scaffolding | `chore(git): configure repository gitignore rules` |
| `ci` | GitHub Actions and CI workflows | `ci(github): add hygiene, secret scan, and test checks` |
| `perf` | Performance improvements | `perf(db): add gist index on warehouse coordinates` |
| `security` | Security hardening or auth/RBAC fixes | `security(auth): enforce organization_id query filtering` |
| `style` | Formatting/whitespace only (no logic change) | `style(web): format dashboard components with prettier` |
| `build` | Dependencies, Dockerfiles, packaging | `build(docker): add core compose profile with postgis` |
| `revert` | Revert a previous commit | `revert: revert "feat(routes): enable live traffic fetch"` |

## Recommended Scopes

- `backend` — FastAPI gateway, REST/WS APIs, auth, RBAC
- `db` — PostgreSQL, PostGIS, Alembic migrations
- `web` — Next.js frontend and dashboards
- `agents` — LangGraph supervisor, specialist agents, MCP tools
- `ml` — Spoilage prediction, demand forecasting, evaluation
- `rag` — Document ingestion, embeddings, vector retrieval
- `simulators` — MQTT GPS & reefer fault-injection simulators
- `integrations` — Open-Meteo, Agmarknet, OSRM, Mailpit, Telegram
- `docker` — Docker Compose profiles & container config
- `github` / `ci` — Templates, CODEOWNERS, GitHub Actions
- `docs` / `governance` — README, license, policies, architecture diagrams

## Examples (Good vs Bad)

- Good: `feat(agents): pause rescue workflow at human approval gate`
- Good: `fix(backend): reject cross-organization shipment updates`
- Good: `docs(readme): link commit conventions and contributor guide`
- Bad: `updated stuff`
- Bad: `fix`
- Bad: `final commit 2`
- Bad: `chore: empty commit` (never pad history artificially)

## Multi-Line Example with Body & Footer

```text
feat(ml): add synthetic spoilage risk scoring baseline

Train a reproducible scikit-learn/XGBoost baseline on seeded
temperature-humidity excursion data for tomatoes, potatoes,
and leafy greens. Outputs represent relative quality risk
only and do not establish microbiological food safety.

Closes #8
```
