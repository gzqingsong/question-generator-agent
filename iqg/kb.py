from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import List, Tuple

try:
    import PyPDF2  # optional
except Exception:  # pragma: no cover
    PyPDF2 = None  # type: ignore


@dataclass
class KBChunk:
    source: str
    text: str


class SimpleKnowledgeBase:
    def __init__(self) -> None:
        self.chunks: List[KBChunk] = []

    def ingest_paths(self, paths: List[str], max_chars_per_chunk: int = 1200) -> int:
        count = 0
        for p in paths:
            path = Path(p)
            if not path.exists():
                continue
            if path.suffix.lower() in {".txt", ".md"}:
                count += self._ingest_text(path, max_chars_per_chunk)
            elif path.suffix.lower() == ".pdf":
                count += self._ingest_pdf(path, max_chars_per_chunk)
        return count

    def _ingest_text(self, path: Path, max_chars: int) -> int:
        text = path.read_text(encoding="utf-8", errors="ignore")
        chunks = _split_text(text, max_chars)
        for ch in chunks:
            self.chunks.append(KBChunk(source=str(path), text=ch))
        return len(chunks)

    def _ingest_pdf(self, path: Path, max_chars: int) -> int:
        if PyPDF2 is None:
            return 0
        content = []
        try:
            with path.open("rb") as f:
                reader = PyPDF2.PdfReader(f)  # type: ignore
                for page in reader.pages:
                    content.append(page.extract_text() or "")
        except Exception:
            return 0
        text = "\n".join(content)
        chunks = _split_text(text, max_chars)
        for ch in chunks:
            self.chunks.append(KBChunk(source=str(path), text=ch))
        return len(chunks)

    def retrieve(self, query: str, top_k: int = 3) -> List[KBChunk]:
        scored: List[Tuple[float, KBChunk]] = []
        for ch in self.chunks:
            s = _simple_overlap_score(query, ch.text)
            scored.append((s, ch))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [c for _, c in scored[:top_k] if _ > 0]


def _split_text(text: str, max_chars: int) -> List[str]:
    text = text.replace("\r", "\n")
    parts: List[str] = []
    buf = []
    size = 0
    for line in text.split("\n"):
        line = line.strip()
        if not line:
            continue
        if size + len(line) + 1 > max_chars:
            if buf:
                parts.append(" ".join(buf))
                buf = []
                size = 0
        buf.append(line)
        size += len(line) + 1
    if buf:
        parts.append(" ".join(buf))
    return parts


def _simple_overlap_score(a: str, b: str) -> float:
    sa = set(_normalize_tokens(a))
    sb = set(_normalize_tokens(b))
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa)


def _normalize_tokens(text: str) -> List[str]:
    for ch in ",.;:!？！，。；：“”'\"()[]{}":
        text = text.replace(ch, " ")
    tokens = [t.strip().lower() for t in text.split() if t.strip()]
    return tokens