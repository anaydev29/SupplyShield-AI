"""Unit tests for Markdown chunker and local cited food-handling RAG retriever."""

from rag.chunker import load_corpus_chunks
from rag.retriever import DEFAULT_CORPUS_DIR, LocalGuidanceRetriever
from rag.service import query_food_guidance


def test_corpus_chunks_preserve_sections_and_products() -> None:
    chunks = load_corpus_chunks(DEFAULT_CORPUS_DIR)
    assert len(chunks) >= 6
    products = {c.product_hint for c in chunks}
    assert {"tomato", "potato", "leafy greens"}.issubset(products)


def test_retriever_ranks_relevant_product_guidance() -> None:
    retriever = LocalGuidanceRetriever.from_directory()
    hits = retriever.search("tomato cooling fault optimal temperature", product="tomato", top_k=2)
    assert len(hits) >= 1
    assert hits[0]["product_hint"] == "tomato"
    assert "source_title" in hits[0] and "section" in hits[0]


def test_query_food_guidance_always_includes_disclaimer() -> None:
    out = query_food_guidance("quantum spacecraft propulsion", top_k=2)
    assert out["results"] == []
    assert "fssai" in out["disclaimer"].lower()
