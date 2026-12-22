# `rag` — Food-Handling Knowledge Base (Local Cited RAG)

Implemented **Stage 11**:
- `corpus/` — Reference post-harvest guides (tomato, potato, leafy greens) clearly marked non-binding
- `chunker.py` — Heading-aware Markdown chunker preserving section citations
- `retriever.py` — Offline zero-dependency TF-IDF cosine retriever (Qdrant-ready interface)
- `service.py` — `query_food_guidance()` attaching FSSAI/FAO non-binding disclaimers

Exposed via `GET /api/v1/knowledge/search?q=<query>&product=<name>` and MCP tool `search_food_guidance`.
