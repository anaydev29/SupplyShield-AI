# `agents` — LangGraph Multi-Agent Orchestrator & MCP Tools

Implemented **Stages 8 & 11**:
- `state.py` — Typed `ShipmentRescueState` shared contract
- `llm_provider.py` — Mock-first `NarrativeLLMProvider` (+ optional local Ollama)
- `grounding.py` — Anti-hallucination validator rejecting unverified IDs or safety guarantees
- `nodes.py` & `graph.py` — 6 core MVP agents + `interrupt_before=["human_approval"]` HITL checkpoint pause
- `mcp_server.py` — 6-tool custom MCP registry + optional `FastMCP` server wrapper
- `observability.py` — Zero-overhead hook ready for self-hosted MIT Langfuse
