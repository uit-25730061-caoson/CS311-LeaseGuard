"""Cross-Reference Multi-Hop Resolver for Vietnamese legal statutes (Hop 2)."""

import re
from typing import Dict, List, Set, Tuple

from src.rag.retriever import RetrievedChunk

# Matches patterns like "khoản 2 Điều 170", "Điều 129", "khoản 2 Điều này"
CROSS_REF_ARTICLE_RE = re.compile(
    r"(?:khoản\s+(\d+)\s+)?Điều\s+(\d+[a-z]?)", flags=re.IGNORECASE | re.UNICODE
)
SELF_CLAUSE_RE = re.compile(
    r"khoản\s+(\d+)\s+Điều\s+này", flags=re.IGNORECASE | re.UNICODE
)


def extract_cross_references(
    text: str, current_article: str
) -> List[Tuple[str, str]]:
    """Return list of (article_number, clause_number_or_empty) referenced in text."""
    refs: List[Tuple[str, str]] = []
    seen: Set[Tuple[str, str]] = set()

    for clause_num in SELF_CLAUSE_RE.findall(text):
        key = (current_article, clause_num)
        if key not in seen:
            seen.add(key)
            refs.append(key)

    for clause_num, article_num in CROSS_REF_ARTICLE_RE.findall(text):
        key = (article_num, clause_num or "")
        if key not in seen:
            seen.add(key)
            refs.append(key)

    return refs


class CrossReferenceResolver:
    """Fetches referenced articles/clauses within the same statute (Hop 2)."""

    def __init__(self, all_chunks: List[Dict[str, str]]) -> None:
        self._by_law_article: Dict[Tuple[str, str], List[Dict[str, str]]] = {}
        self._by_law_article_clause: Dict[Tuple[str, str, str], Dict[str, str]] = {}

        for chunk in all_chunks:
            law = chunk["law_name"]
            art = chunk["article_number"]
            clause = chunk.get("clause_number") or ""
            self._by_law_article.setdefault((law, art), []).append(chunk)
            if clause:
                self._by_law_article_clause[(law, art, clause)] = chunk

    def resolve(
        self, retrieved: List[RetrievedChunk], max_hop2_chunks: int = 3
    ) -> List[RetrievedChunk]:
        """Resolve cross-references from Hop-1 chunks and return additional Hop-2 chunks."""
        existing_ids = {c.chunk_id for c in retrieved}
        hop2_chunks: List[RetrievedChunk] = []

        for chunk in retrieved:
            art_match = re.search(r"Điều\s+(\d+[a-z]?)", chunk.citation)
            current_art = art_match.group(1) if art_match else ""
            # Only scan body after the first heading line so we don't self-match the header
            body_lines = chunk.text.splitlines()
            body = "\n".join(body_lines[1:]) if len(body_lines) > 1 else chunk.text

            refs = extract_cross_references(body, current_article=current_art)
            for ref_art, ref_clause in refs:
                candidates: List[Dict[str, str]] = []
                if ref_clause and (chunk.law_name, ref_art, ref_clause) in self._by_law_article_clause:
                    candidates = [self._by_law_article_clause[(chunk.law_name, ref_art, ref_clause)]]
                elif (chunk.law_name, ref_art) in self._by_law_article:
                    candidates = self._by_law_article[(chunk.law_name, ref_art)]

                for cand in candidates:
                    if cand["chunk_id"] in existing_ids:
                        continue
                    existing_ids.add(cand["chunk_id"])
                    hop2_chunks.append(
                        RetrievedChunk(
                            chunk_id=cand["chunk_id"],
                            law_name=cand["law_name"],
                            citation=cand["citation"],
                            text=cand["text"],
                            score=round(chunk.score * 0.9, 4),
                            bm25_score=0.0,
                            semantic_score=0.0,
                        )
                    )
                    if len(hop2_chunks) >= max_hop2_chunks:
                        return hop2_chunks

        return hop2_chunks
