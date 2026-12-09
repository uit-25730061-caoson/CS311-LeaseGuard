from dataclasses import dataclass
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


@dataclass(frozen=True)
class Settings:
    fpt_api_key: str = os.getenv("FPT_API_KEY", "")
    fpt_api_url: str = os.getenv("FPT_API_URL", "https://mkp-api.fptcloud.com")
    default_llm_model: str = os.getenv("DEFAULT_LLM_MODEL", "Llama-3.3-70B-Instruct")

    embedding_model: str = os.getenv("EMBEDDING_MODEL", "BAAI/bge-m3")
    reranker_model: str = os.getenv("RERANKER_MODEL", "BAAI/bge-reranker-v2-m3")

    ocr_confidence_threshold: float = float(os.getenv("OCR_CONFIDENCE_THRESHOLD", "0.75"))
    retrieval_abstention_threshold: float = float(
        os.getenv("RETRIEVAL_ABSTENTION_THRESHOLD", "0.55")
    )
    max_crag_retries: int = int(os.getenv("MAX_CRAG_RETRIES", "1"))

    raw_laws_dir: Path = BASE_DIR / "data" / "raw"
    processed_dir: Path = BASE_DIR / "data" / "processed"
    contracts_dir: Path = BASE_DIR / "data" / "sample_contracts"
    vector_store_dir: Path = BASE_DIR / "data" / "vector_store"


settings = Settings()
