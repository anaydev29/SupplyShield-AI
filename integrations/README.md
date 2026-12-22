# `integrations` — External Open-API, Routing & Notification Adapters

Implemented **Stages 7 & 9** with zero mandatory paid APIs and offline fixture fallbacks:
- `geo.py` — Portable Haversine distance, road detour factor, and drive-time math
- `weather.py` — Cached Open-Meteo adapter (`CC-BY 4.0` non-commercial free tier attribution + offline fixture)
- `routing.py` — Self-hosted OSRM route comparison (+ offline estimate fallback)
- `notifications.py` — `dry_run` (default safe log), `smtp` (Mailpit `:1025`), and optional free `telegram` Bot API
