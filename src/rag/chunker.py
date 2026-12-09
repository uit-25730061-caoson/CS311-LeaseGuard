"""Structure-aware legal chunker preserving Điều -> Khoản hierarchy."""

from dataclasses import dataclass, asdict
import re
from typing import Dict, List, Optional


ARTICLE_PATTERN = re.compile(r"(?m)^(Điều\s+(\d+[a-z]?)\.\s*([^\n]*))")
CLAUSE_PATTERN = re.compile(r"(?m)^(\d+)\.\s+")


@dataclass
class LegalChunk:
    chunk_id: str
    law_name: str
    article_number: str
    article_title: str
    clause_number: Optional[str]
    citation: str
    text: str

    def to_dict(self) -> Dict[str, Optional[str]]:
        return asdict(self)


def chunk_legal_document(text: str, law_name: str, law_code: str) -> List[LegalChunk]:
    """Split Vietnamese legal text into Điều/Khoản chunks with exact citations."""
    normalized = text.replace("\r\n", "\n").strip()
    article_matches = list(ARTICLE_PATTERN.finditer(normalized))
    chunks: List[LegalChunk] = []

    for idx, match in enumerate(article_matches):
        article_num = match.group(2).strip()
        article_title = match.group(3).strip()
        start = match.end()
        end = article_matches[idx + 1].start() if idx + 1 < len(article_matches) else len(normalized)
        body = normalized[start:end].strip()

        clause_matches = list(CLAUSE_PATTERN.finditer(body))
        if not clause_matches:
            citation = f"Điều {article_num} {law_name}"
            chunks.append(
                LegalChunk(
                    chunk_id=f"{law_code}_D{article_num}",
                    law_name=law_name,
                    article_number=article_num,
                    article_title=article_title,
                    clause_number=None,
                    citation=citation,
                    text=f"Điều {article_num}. {article_title}\n{body}".strip(),
                )
            )
            continue

        for c_idx, c_match in enumerate(clause_matches):
            clause_num = c_match.group(1)
            c_start = c_match.start()
            c_end = (
                clause_matches[c_idx + 1].start()
                if c_idx + 1 < len(clause_matches)
                else len(body)
            )
            clause_text = body[c_start:c_end].strip()
            citation = f"Khoản {clause_num} Điều {article_num} {law_name}"
            chunks.append(
                LegalChunk(
                    chunk_id=f"{law_code}_D{article_num}_K{clause_num}",
                    law_name=law_name,
                    article_number=article_num,
                    article_title=article_title,
                    clause_number=clause_num,
                    citation=citation,
                    text=f"Điều {article_num}. {article_title}\n{clause_text}".strip(),
                )
            )

    return chunks
