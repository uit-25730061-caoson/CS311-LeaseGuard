"""Hybrid Retriever combining BM25 lexical search with dense/semantic search via RRF."""

from dataclasses import dataclass
import re
from typing import Dict, List, Optional

import numpy as np
from rank_bm25 import BM25Okapi
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from src.config import settings
from src.rag.indexer import load_legal_chunks


def tokenize_vi(text: str) -> List[str]:
    """Simple Vietnamese-friendly lowercase word tokenizer."""
    return re.findall(r"[\w]+", text.lower(), flags=re.UNICODE)


@dataclass
class RetrievedChunk:
    chunk_id: str
    law_name: str
    citation: str
    text: str
    score: float
    bm25_score: float
    semantic_score: float


class HybridRetriever:
    """BM25 + Semantic (BGE-M3 or TF-IDF fallback) retriever with Reciprocal Rank Fusion."""

    def __init__(
        self,
        chunks: Optional[List[Dict[str, str]]] = None,
        use_dense_model: bool = False,
        rrf_k: int = 60,
    ) -> None:
        self.chunks = chunks if chunks is not None else load_legal_chunks()
        if not self.chunks:
            raise ValueError("Cannot initialize HybridRetriever with an empty chunk list.")
        self.rrf_k = rrf_k
        self.use_dense_model = use_dense_model

        self._corpus_texts = [f"{c['citation']}. {c['text']}" for c in self.chunks]
        self._tokenized_corpus = [tokenize_vi(t) for t in self._corpus_texts]
        self._bm25 = BM25Okapi(self._tokenized_corpus)

        self._dense_model = None
        self._dense_embeddings = None
        self._tfidf_vectorizer = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)
        self._tfidf_matrix = self._tfidf_vectorizer.fit_transform(self._corpus_texts)

        if self.use_dense_model:
            from sentence_transformers import SentenceTransformer

            self._dense_model = SentenceTransformer(settings.embedding_model)
            self._dense_embeddings = self._dense_model.encode(
                self._corpus_texts, normalize_embeddings=True
            )

    def _semantic_scores(self, query: str) -> np.ndarray:
        if self._dense_model is not None and self._dense_embeddings is not None:
            q_emb = self._dense_model.encode([query], normalize_embeddings=True)
            return np.dot(self._dense_embeddings, q_emb[0])
        q_vec = self._tfidf_vectorizer.transform([query])
        return cosine_similarity(self._tfidf_matrix, q_vec).ravel()

    def search(self, query: str, top_k: int = 5, mode: str = "hybrid") -> List[RetrievedChunk]:
        """Retrieve top_k legal chunks using 'hybrid', 'bm25', or 'semantic' mode."""
        q_tokens = tokenize_vi(query)
        bm25_raw = np.asarray(self._bm25.get_scores(q_tokens), dtype=float)
        sem_raw = np.asarray(self._semantic_scores(query), dtype=float)

        bm25_ranks = np.argsort(-bm25_raw)
        sem_ranks = np.argsort(-sem_raw)

        n = len(self.chunks)
        rrf_scores = np.zeros(n, dtype=float)
        for rank, idx in enumerate(bm25_ranks, start=1):
            if bm25_raw[idx] > 0:
                rrf_scores[idx] += 1.0 / (self.rrf_k + rank)
        for rank, idx in enumerate(sem_ranks, start=1):
            if sem_raw[idx] > 0:
                rrf_scores[idx] += 1.0 / (self.rrf_k + rank)

        if mode == "bm25":
            final_scores = bm25_raw
        elif mode == "semantic":
            final_scores = sem_raw
        else:
            # Blend RRF rank signal with raw semantic similarity so irrelevant queries score low
            max_rrf = 2.0 / (self.rrf_k + 1)
            norm_rrf = rrf_scores / max_rrf
            final_scores = 0.5 * norm_rrf + 0.5 * np.clip(sem_raw, 0.0, 1.0)

        top_indices = np.argsort(-final_scores)[:top_k]
        results: List[RetrievedChunk] = []
        for idx in top_indices:
            c = self.chunks[int(idx)]
            results.append(
                RetrievedChunk(
                    chunk_id=c["chunk_id"],
                    law_name=c["law_name"],
                    citation=c["citation"],
                    text=c["text"],
                    score=float(final_scores[idx]),
                    bm25_score=float(bm25_raw[idx]),
                    semantic_score=float(sem_raw[idx]),
                )
            )
        return results
