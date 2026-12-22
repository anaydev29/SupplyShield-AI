# Ready-to-Post Community Launch Copy (`v0.1.0`)

Replace `[ATTACH 30s DEMO VIDEO/GIF]` before posting. Every metric below reflects the verified `v0.1.0` state.

---

## 1. LinkedIn Post (Best for India + AgriTech + Agentic AI)

A truck carrying 5,000 kg of fresh tomatoes from Bihar to Patna hits a 9.5-hour traffic delay — and its refrigeration unit fails.

Most tracking tools only say: *"Your shipment is delayed."*

So I built **SupplyShield AI** — an open-source, **zero-mandatory-cost, local-first Agentic AI** platform that detects perishable supply-chain risk, predicts relative spoilage deterioration, finds nearby compatible cold storage or split-buyer orders, compares routes, and coordinates food rescue **only after human approval**.

What is already live in **v0.1.0**:
- **FastAPI + 22 SQLAlchemy models** (SQLite-portable locally + PostgreSQL 16 / PostGIS)
- **Argon2id + JWT RBAC + strict organization isolation**
- **LangGraph 6-agent workflow** with anti-hallucination grounding check + HITL pause/resume
- **Spoilage-risk ML baseline** (`Ridge` vs `XGBoost` on synthetic demo data — never claims food-safety certification)
- **Next.js 15 Command Center** with agricultural Light/Dark mode + **MapLibre / OpenFreeMap** (no API key)
- **Local cited RAG + 6 custom MCP tools** + **82 passing tests** + **4/4 green GitHub Actions checks**

We are welcoming contributors (Python, Next.js, LangGraph, ML, IoT, Docs, Design)!  
There are **100+ scoped issues** across `v0.2.0` → `v1.0.0`, including beginner-friendly `good first issue` tasks.

[ATTACH 30s DEMO VIDEO/GIF]

GitHub: https://github.com/rajshekharbind/SupplyShield-AI  
Discussions: https://github.com/rajshekharbind/SupplyShield-AI/discussions/104

*(Comment on an issue to request assignment before opening a PR!)*

#OpenSource #AgenticAI #LangGraph #AgriTech #FoodWaste #FastAPI #NextJS #MachineLearning #BuildInPublic #India

---

## 2. X / Twitter Short Thread

**Tweet 1:**  
Most food-tracking tools say: "Your truck is delayed."  
I built **SupplyShield AI** — an open-source, local-first Agentic AI platform that analyzes spoilage risk, matches cold storage & split buyers, compares routes, and waits for **human approval** before acting.  
Zero paid APIs required. [ATTACH 30s VIDEO]

**Tweet 2:**  
Under the hood (`v0.1.0`):  
- FastAPI + PostGIS (22 models, Argon2id/JWT RBAC)  
- LangGraph 6-agent orchestrator + grounding check  
- XGBoost synthetic spoilage baseline (with Model Card & honest disclaimers)  
- Next.js 15 + MapLibre + OpenFreeMap (Light/Dark Agri UI)  
- Local RAG + 6 MCP tools · 82 tests passing · 4/4 green CI

**Tweet 3:**  
Looking for open-source contributors!  
100+ scoped issues (`v0.2.0` → `v1.0.0`), GitHub Codespaces ready, Apache-2.0, and assignment-first PR workflow.  
Repo: https://github.com/rajshekharbind/SupplyShield-AI

---

## 3. Reddit (`r/developersIndia`, `r/opensource`, `r/LangChain`)

**Title:** `Show r/developersIndia: SupplyShield AI — open-source, $0 local-first Agentic AI food rescue platform (FastAPI, Next.js 15, LangGraph, PostGIS)`

Hi everyone! I just released **v0.1.0** of **SupplyShield AI** (Apache-2.0):  
https://github.com/rajshekharbind/SupplyShield-AI

It monitors perishable shipments (demo corridor: Bihar → Patna tomatoes), estimates relative spoilage risk with an honest synthetic baseline (`is_safety_guarantee=false`), finds nearby cold storage and split buyers without inventing demand, compares routes (self-hosted OSRM or offline fallback), and pauses at a LangGraph `interrupt_before` gate for human approval.

Why it might be interesting for contributors:
- Runs 100% locally with zero paid API keys (SQLite or Docker Compose + PostGIS)
- 82 passing pytest tests, clean Next.js 15 build, 4/4 green CI checks
- Open issues across backend, frontend, PostGIS, LangGraph, MCP, ML, RAG, IoT, security, and docs
- Honest disclaimers everywhere (synthetic data labeled `DEMO DATA`, ML never claims microbiological safety)

Would love feedback on the architecture — and if anyone wants to contribute, comment on any open issue to get assigned!

---

## 4. Awesome-List PR Pitch (After Checking Each List's Rules)

```text
- [SupplyShield AI](https://github.com/rajshekharbind/SupplyShield-AI) - Open-source, local-first Agentic AI platform for perishable food supply-chain monitoring, spoilage-risk estimation, warehouse/buyer matching, and human-approved food rescue (Apache-2.0, LangGraph, FastAPI, Next.js 15).
```
