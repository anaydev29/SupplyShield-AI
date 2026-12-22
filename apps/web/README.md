# `apps/web` — Next.js 15 Frontend

Implemented **Stage 10** web dashboard built with Next.js (App Router), React 19, TypeScript, Tailwind CSS v4, Lucide icons, and **MapLibre GL JS + OpenFreeMap** vector tiles (no API key required).

## Routes
- `/` — 3-column **Rescue Command Center** (shipments, live map, temperature sparkline, HITL card)
- `/rescue-planner` — **1,000 kg Split-Buyer & Route Comparison Planner**
- `/warehouses` — **Cold-Storage Capacity Explorer** with temperature-zone filter
- `/agents` — **LangGraph Multi-Agent Execution Trace Viewer**
- `/audit` — **Immutable Audit Log Viewer**
- `/login` — **FastAPI JWT Sign-In** (with Demo Mode bypass)

## Commands
```bash
cd apps/web
cp .env.local.example .env.local
npm install
npm run dev        # http://localhost:3000
npm run typecheck  # tsc --noEmit
npm run build      # production build
```

All default UI previews visibly badge `DEMO DATA` and show synthetic Bihar → Patna records until signed in against a live FastAPI backend.
