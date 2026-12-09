"""Naive RAG baseline for Sprint 1 and Ablation Study comparison."""

from dataclasses import dataclass
from typing import List, Optional

from src.llm.client import LLMClient
from src.rag.retriever import HybridRetriever, RetrievedChunk

NAIVE_SYSTEM_PROMPT = (
    "Bạn là trợ lý pháp lý hỗ trợ sinh viên rà soát hợp đồng thuê trọ và hợp đồng lao động. "
    "Hãy trả lời ngắn gọn, rõ ràng bằng tiếng Việt dựa trên các đoạn văn bản luật được cung cấp "
    "và nêu rõ Điều/Khoản tham chiếu."
)


@dataclass
class RAGResponse:
    query: str
    answer: str
    retrieved_chunks: List[RetrievedChunk]


class NaiveRAGBaseline:
    """Single-pass retrieve -> generate baseline without CRAG or Abstention Gate."""

    def __init__(
        self,
        retriever: Optional[HybridRetriever] = None,
        llm_client: Optional[LLMClient] = None,
        top_k: int = 3,
    ) -> None:
        self.retriever = retriever or HybridRetriever()
        self.llm_client = llm_client or LLMClient()
        self.top_k = top_k

    def answer(self, query: str) -> RAGResponse:
        chunks = self.retriever.search(query, top_k=self.top_k, mode="hybrid")
        context = "\n\n".join(f"[{c.citation}]\n{c.text}" for c in chunks)
        user_prompt = (
            f"### Ngữ cảnh văn bản luật:\n{context}\n\n"
            f"### Câu hỏi / Điều khoản cần rà soát:\n{query}\n\n"
            "### Phân tích:"
        )
        reply = self.llm_client.chat(
            user_prompt=user_prompt,
            system_prompt=NAIVE_SYSTEM_PROMPT,
            temperature=0.1,
        )
        return RAGResponse(query=query, answer=reply, retrieved_chunks=chunks)
