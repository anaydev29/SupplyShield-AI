"""Heading-aware Markdown chunker preserving document and section citations."""

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class DocumentChunk:
    chunk_id: str
    doc_id: str
    source_title: str
    section: str
    text: str
    product_hint: str


def _infer_product_hint(filename: str) -> str:
    lower = filename.lower()
    if "tomato" in lower:
        return "tomato"
    if "potato" in lower:
        return "potato"
    if "leafy" in lower or "green" in lower:
        return "leafy greens"
    return "general"


def chunk_markdown_file(path: Path) -> list[DocumentChunk]:
    """Split a Markdown document by H2 sections while preserving citation metadata."""
    content = path.read_text(encoding="utf-8")
    lines = content.splitlines()
    title = path.stem.replace("_", " ").title()
    product_hint = _infer_product_hint(path.name)

    sections: list[tuple[str, list[str]]] = []
    current_section = "Overview"
    buf: list[str] = []

    for line in lines:
        if line.startswith("# "):
            title = line[2:].strip()
        elif line.startswith("## "):
            text = "\n".join(buf).strip()
            if text:
                sections.append((current_section, buf))
            current_section = line[3:].strip()
            buf = []
        else:
            buf.append(line)

    if "\n".join(buf).strip():
        sections.append((current_section, buf))

    chunks: list[DocumentChunk] = []
    for idx, (section, sec_lines) in enumerate(sections):
        body = "\n".join(sec_lines).strip()
        if not body:
            continue
        chunks.append(
            DocumentChunk(
                chunk_id=f"{path.stem}:{idx}",
                doc_id=path.stem,
                source_title=title,
                section=section,
                text=body,
                product_hint=product_hint,
            )
        )
    return chunks


def load_corpus_chunks(corpus_dir: Path) -> list[DocumentChunk]:
    """Load and chunk every Markdown file inside a local corpus directory."""
    if not corpus_dir.exists():
        return []
    chunks: list[DocumentChunk] = []
    for md_file in sorted(corpus_dir.glob("*.md")):
        chunks.extend(chunk_markdown_file(md_file))
    return chunks
