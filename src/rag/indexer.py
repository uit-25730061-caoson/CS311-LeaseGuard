"""Build structure-aware legal chunks JSONL from raw Vietnamese statutes."""

import json
from pathlib import Path
from typing import Dict, List, Tuple

from src.config import settings
from src.rag.chunker import LegalChunk, chunk_legal_document

LAW_REGISTRY: List[Tuple[str, str, str]] = [
    ("luat_nha_o_2023.txt", "Luật Nhà ở 2023", "LNO2023"),
    ("blds_2015.txt", "BLDS 2015", "BLDS2015"),
    ("blld_2019.txt", "BLLĐ 2019", "BLLD2019"),
]


def build_legal_chunks(
    raw_dir: Path = settings.raw_laws_dir,
    output_path: Path = settings.processed_dir / "legal_chunks.jsonl",
) -> List[LegalChunk]:
    """Parse all registered raw statute files and save chunks to JSONL."""
    all_chunks: List[LegalChunk] = []

    for filename, law_name, law_code in LAW_REGISTRY:
        file_path = raw_dir / filename
        if not file_path.exists():
            continue
        raw_text = file_path.read_text(encoding="utf-8")
        chunks = chunk_legal_document(raw_text, law_name=law_name, law_code=law_code)
        all_chunks.extend(chunks)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as f:
        for chunk in all_chunks:
            f.write(json.dumps(chunk.to_dict(), ensure_ascii=False) + "\n")

    return all_chunks


def load_legal_chunks(
    chunks_path: Path = settings.processed_dir / "legal_chunks.jsonl",
) -> List[Dict[str, str]]:
    """Load pre-indexed legal chunks from JSONL."""
    if not chunks_path.exists():
        raise FileNotFoundError(
            f"Legal chunks file not found at {chunks_path}. Run `python -m src.rag.indexer` first."
        )
    records: List[Dict[str, str]] = []
    with chunks_path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    return records


if __name__ == "__main__":
    chunks = build_legal_chunks()
    print(f"Indexed {len(chunks)} legal chunks into {settings.processed_dir / 'legal_chunks.jsonl'}")
