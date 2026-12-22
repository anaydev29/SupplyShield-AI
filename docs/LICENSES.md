# Third-Party Licenses, API Limits & Policy Notes

> Last verified: December 2026. Re-verify provider terms before deploying commercially.

## 1. Core Local-First Stack (OSI-Friendly)

| Component | License | Local-First | Notes / Restrictions |
| :--- | :--- | :---: | :--- |
| FastAPI / Uvicorn / Pydantic | MIT | Yes | Core backend & validation |
| SQLAlchemy / Alembic | MIT | Yes | ORM & migrations |
| PostgreSQL 16 | PostgreSQL License | Yes | Primary database |
| PostGIS | GPL-2.0+ (server) | Yes | Used as external database service |
| Valkey | BSD 3-Clause | Yes | Chosen over Redis 8 (AGPLv3/RSALv2/SSPLv1) |
| Celery | BSD 3-Clause | Yes | Background jobs & scheduled checks |
| Eclipse Mosquitto | EPL-2.0 / EDL-1.0 | Yes | Lightweight MQTT broker |
| Mailpit | MIT | Yes | Local dev SMTP capture (no real external mail) |
| Next.js / React / Tailwind / shadcn/ui | MIT | Yes | Web frontend |
| MapLibre GL JS | BSD 3-Clause | Yes | Vector map renderer |
| LangGraph / LangChain Core | MIT | Yes | Multi-agent state orchestration |
| FastMCP | Apache-2.0 | Yes | Custom MCP tool servers |
| scikit-learn / Pandas / NumPy | BSD 3-Clause | Yes | Tabular spoilage ML baseline |
| XGBoost | Apache-2.0 | Yes | Gradient boosting spoilage model |
| Google OR-Tools | Apache-2.0 | Yes | Vehicle routing & split matching |
| Qdrant (self-hosted) | Apache-2.0 | Yes | Vector store (`--profile ai`) |
| Sentence-Transformers / BGE | Apache-2.0 / MIT | Yes | Local embeddings |
| Ollama (software) | MIT | Yes | **Verify each downloaded model weight license separately** |
| Langfuse (core self-hosted) | MIT | Yes | EE features are separate commercial license |
| SeaweedFS (core) | Apache-2.0 | Yes | Optional S3-compatible storage (local FS used in MVP) |
| Activepieces CE | MIT | Yes | Optional visual automation adapter |

## 2. External Free APIs & Important Restrictions

| API / Service | Cost / License | Key Required? | Verified Limits & Restrictions |
| :--- | :--- | :---: | :--- |
| **OpenFreeMap** | Public tiles free (donation-funded) | No | No request caps on public server; offline download capped (~3,000 tiles / 50 MB). No commercial SLA |
| **Open-Meteo** | Free tier: **CC-BY 4.0 (NON-COMMERCIAL ONLY)** | No | 10,000 calls/day, 5,000/hr, 600/min per IP. Commercial use requires paid plan or self-hosting (server code AGPL-3.0) |
| **OSRM Public Demo** | Demo server only | No | ~1 req/sec, no SLA, no production use. Self-host OSRM (BSD-2) or Valhalla (MIT) for real routing |
| **OSM Nominatim** | Public server | No (User-Agent req.) | Strict max 1 req/sec, no autocomplete, no bulk geocoding, must cache |
| **Agmarknet (data.gov.in)** | Open Govt Data (India) | **Yes** (free account) | ~1,000 req/hr default, paginated (up to 1,000 records/page). Resource ID `9ef84268-d588-465a-a308-a864a43d0070` |
| **Google Gemini API Free Tier** | Proprietary free tier | **Yes** | Strict RPM/TPM/RPD caps. **Free-tier inputs may be reviewed & used to improve Google products — never send PII/private partner data** |
| **Groq API Free Tier** | Proprietary free tier | **Yes** | Org-pooled caps (~30 RPM, ~1,000 RPD, ~8,000 TPM, ~200,000 TPD on standard models) |
| **Telegram Bot API** | Free platform API | **Yes** (`@BotFather`) | ~1 msg/s per chat, 20 msg/min per group, ~30 msg/s global; 20 MB download / 50 MB upload |
| **Twilio Free Trial** | Paid after trial | Yes | Expires in 30 days, max 5 verified numbers, 50 msgs/day, trial watermark — avoid for MVP |

## 3. Copyleft / Non-OSI Dependencies Kept Out of Core

- **MinIO (AGPL-3.0):** Excluded from core; use local filesystem or Apache-2.0 SeaweedFS.
- **Ultralytics YOLO (AGPL-3.0):** Excluded from core; future CV triage uses OpenCV + Apache/MIT Hugging Face models (e.g., RT-DETR).
- **n8n (Sustainable Use License — Fair-code):** Not OSI open source; keep strictly an optional external webhook integration.
- **Redis 8 (tri-licensed incl. AGPLv3/RSALv2/SSPLv1):** Replaced by **Valkey (BSD 3-Clause)**.
