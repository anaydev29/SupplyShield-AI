"""Unified zero-cost-first LLM narrative adapter (mock default, optional Ollama)."""

import json
import urllib.request
from typing import Any


class NarrativeLLMProvider:
    """Draft plain-language rescue explanations strictly from grounded tool JSON.

    Defaults to `mock` so CI and low-RAM laptops run instantaneously with $0 cost.
    """

    def __init__(
        self,
        *,
        provider: str = "mock",
        ollama_base_url: str = "http://localhost:11434",
        ollama_model: str = "qwen2.5:3b",
    ) -> None:
        self.provider = provider
        self.ollama_base_url = ollama_base_url.rstrip("/")
        self.ollama_model = ollama_model

    def _mock_narrative(self, facts: dict[str, Any]) -> str:
        top = facts["recommendations"][0] if facts.get("recommendations") else None
        top_line = (
            f"Top grounded option: {top['title']} "
            f"(est. INR {top.get('estimated_cost_inr', 0):.0f}, risk={top['relative_risk']})."
            if top
            else "No verified rescue option available; escalate to human ops admin."
        )
        return (
            f"Shipment {facts.get('shipment_code', 'unknown')} "
            f"({facts.get('quantity_kg', 0):.0f} kg {facts.get('product_name', 'produce')}) "
            f"shows relative spoilage-risk score {facts.get('risk_score', 0):.1f}/100 "
            f"({facts.get('risk_level', 'unknown')}). {top_line} "
            "Human approval is required before any dispatch or reservation. "
            "Risk estimates do not establish microbiological food safety."
        )

    def summarize(self, facts: dict[str, Any]) -> tuple[str, str]:
        """Return `(narrative_text, provider_used)` with graceful fallback to `mock`."""
        if self.provider == "ollama":
            prompt = (
                "Summarize these verified food-rescue facts in 3 concise sentences. "
                "Do NOT invent numbers, capacities, IDs, prices, or food-safety guarantees.\n"
                f"FACTS_JSON:\n{json.dumps(facts, indent=2)}"
            )
            body = json.dumps(
                {"model": self.ollama_model, "prompt": prompt, "stream": False}
            ).encode("utf-8")
            req = urllib.request.Request(
                f"{self.ollama_base_url}/api/generate",
                data=body,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            try:
                with urllib.request.urlopen(req, timeout=12) as resp:
                    payload = json.loads(resp.read().decode("utf-8"))
                text = str(payload.get("response", "")).strip()
                if text:
                    return text, f"ollama:{self.ollama_model}"
            except Exception:
                pass

        return self._mock_narrative(facts), "mock"
