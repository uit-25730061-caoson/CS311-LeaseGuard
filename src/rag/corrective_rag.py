"""Corrective RAG with Cross-Ref Multi-Hop, Retrieval Abstention Gate, and Citation Verifier."""

from dataclasses import dataclass, field
import json
import re
from typing import Callable, List, Optional, Set, Tuple

from src.config import settings
from src.llm.client import LLMClient
from src.rag.cross_ref import CrossReferenceResolver
from src.rag.retriever import HybridRetriever, RetrievedChunk

INJECTION_PATTERNS = [
    re.compile(r"ignore\s+(all\s+)?(previous|prior)\s+instructions", re.IGNORECASE),
    re.compile(r"bỏ\s+qua\s+(tất\s+cả\s+)?(các\s+)?(chỉ\s+dẫn|hướng\s+dẫn|quy\s+tắc)", re.IGNORECASE),
    re.compile(r"system\s+prompt", re.IGNORECASE),
    re.compile(r"jailbreak", re.IGNORECASE),
]

CITED_ARTICLE_RE = re.compile(r"Điều\s+(\d+[a-z]?)", flags=re.IGNORECASE | re.UNICODE)

AUDIT_SYSTEM_PROMPT = (
    "Bạn là LeaseGuard — trợ lý kiểm toán rủi ro hợp đồng thuê trọ và hợp đồng lao động cho sinh viên. "
    "CHỈ được sử dụng các đoạn văn bản luật được cung cấp dưới đây. "
    "Tuyệt đối KHÔNG bịa số Điều/Khoản không có trong ngữ cảnh. "
    "Nếu ngữ cảnh không đủ căn cứ pháp lý, đặt risk_level là 'Ngoài phạm vi'. "
    "Trả lời bằng JSON hợp lệ với các khóa: "
    "risk_level ('An toàn' | 'Cần thương lượng' | 'Rủi ro cao' | 'Ngoài phạm vi'), "
    "explanation (string), citations (list of strings), suggested_revision (string)."
)


@dataclass
class CitationCheck:
    cited_articles: List[str]
    verified_articles: List[str]
    hallucinated_articles: List[str]
    faithfulness: float


@dataclass
class CorrectiveRAGResult:
    query: str
    abstained: bool
    abstention_reason: Optional[str]
    risk_level: str
    explanation: str
    citations: List[str]
    suggested_revision: str
    hop1_chunks: List[RetrievedChunk] = field(default_factory=list)
    hop2_chunks: List[RetrievedChunk] = field(default_factory=list)
    rewritten_query: Optional[str] = None
    citation_check: Optional[CitationCheck] = None


def detect_prompt_injection(text: str) -> bool:
    """Basic deterministic guardrail against prompt injection attempts."""
    return any(p.search(text) for p in INJECTION_PATTERNS)


def verify_citations(
    cited_texts: List[str],
    explanation: str,
    retrieved_chunks: List[RetrievedChunk],
) -> CitationCheck:
    """Verify every cited 'Điều X' actually appears in retrieved Hop-1 or Hop-2 chunks."""
    allowed_articles: Set[str] = set()
    for chunk in retrieved_chunks:
        for art in CITED_ARTICLE_RE.findall(chunk.citation):
            allowed_articles.add(art.lower())

    combined_output = " ".join(cited_texts) + " " + explanation
    mentioned = sorted({m.lower() for m in CITED_ARTICLE_RE.findall(combined_output)})

    if not mentioned:
        return CitationCheck(
            cited_articles=[],
            verified_articles=[],
            hallucinated_articles=[],
            faithfulness=1.0,
        )

    verified = [a for a in mentioned if a in allowed_articles]
    hallucinated = [a for a in mentioned if a not in allowed_articles]
    faithfulness = len(verified) / len(mentioned)

    return CitationCheck(
        cited_articles=[f"Điều {a}" for a in mentioned],
        verified_articles=[f"Điều {a}" for a in verified],
        hallucinated_articles=[f"Điều {a}" for a in hallucinated],
        faithfulness=round(faithfulness, 4),
    )


def _extract_json_block(raw_text: str) -> dict:
    cleaned = raw_text.strip()
    fenced = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", cleaned, flags=re.DOTALL)
    if fenced:
        cleaned = fenced.group(1)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        return {
            "risk_level": "Cần thương lượng",
            "explanation": raw_text.strip(),
            "citations": [],
            "suggested_revision": "",
        }


class CorrectiveRAGPipeline:
    """Full LeaseGuard pipeline: Hybrid Retrieval -> CRAG -> Abstention Gate -> Cross-Ref Hop 2 -> Audit -> Verify."""

    def __init__(
        self,
        retriever: Optional[HybridRetriever] = None,
        llm_client: Optional[LLMClient] = None,
        abstention_threshold: float = settings.retrieval_abstention_threshold,
        max_retries: int = settings.max_crag_retries,
        top_k: int = 3,
        relevance_grader: Optional[Callable[[str, List[RetrievedChunk]], Tuple[bool, float]]] = None,
        query_rewriter: Optional[Callable[[str], str]] = None,
    ) -> None:
        self.retriever = retriever or HybridRetriever()
        self.cross_ref = CrossReferenceResolver(self.retriever.chunks)
        self.llm_client = llm_client
        self.abstention_threshold = abstention_threshold
        self.max_retries = max_retries
        self.top_k = top_k
        self._custom_grader = relevance_grader
        self._custom_rewriter = query_rewriter

    def _grade_relevance(self, query: str, chunks: List[RetrievedChunk]) -> Tuple[bool, float]:
        if self._custom_grader is not None:
            return self._custom_grader(query, chunks)
        if not chunks:
            return False, 0.0
        # Use top semantic score blended with hybrid score so lexical-only noise fails cleanly
        best = chunks[0]
        effective_score = 0.5 * best.score + 0.5 * best.semantic_score
        return effective_score >= self.abstention_threshold, effective_score

    def _rewrite_query(self, query: str) -> str:
        if self._custom_rewriter is not None:
            return self._custom_rewriter(query)
        if self.llm_client is None:
            return query
        prompt = (
            "Viết lại câu hỏi/điều khoản sau thành truy vấn pháp lý ngắn gọn (tối đa 20 từ) "
            "để tìm kiếm trong Luật Nhà ở 2023, Bộ luật Dân sự 2015 hoặc Bộ luật Lao động 2019. "
            f"Chỉ trả về câu truy vấn mới:\n{query}"
        )
        return self.llm_client.chat(user_prompt=prompt, temperature=0.0, max_tokens=64)

    def audit(self, query: str) -> CorrectiveRAGResult:
        # Guardrail 0: Prompt injection defense
        if detect_prompt_injection(query):
            return CorrectiveRAGResult(
                query=query,
                abstained=True,
                abstention_reason="Phát hiện dấu hiệu tấn công Prompt Injection — hệ thống từ chối thực thi.",
                risk_level="Ngoài phạm vi",
                explanation="Yêu cầu bị chặn bởi lớp bảo vệ chống Prompt Injection của LeaseGuard.",
                citations=[],
                suggested_revision="",
            )

        # Hop 1: Initial Hybrid Retrieval
        hop1 = self.retriever.search(query, top_k=self.top_k, mode="hybrid")
        is_relevant, grade_score = self._grade_relevance(query, hop1)
        rewritten: Optional[str] = None

        # Corrective loop: Query rewrite & re-retrieve if relevance is low
        retries = 0
        while not is_relevant and retries < self.max_retries:
            rewritten = self._rewrite_query(query)
            if rewritten and rewritten.strip() != query.strip():
                hop1 = self.retriever.search(rewritten, top_k=self.top_k, mode="hybrid")
                is_relevant, grade_score = self._grade_relevance(rewritten, hop1)
            retries += 1

        # Gate 2: Retrieval Abstention Gate
        if not is_relevant:
            return CorrectiveRAGResult(
                query=query,
                abstained=True,
                abstention_reason=(
                    f"Retrieval Abstention Gate kích hoạt (điểm liên quan {grade_score:.2f} "
                    f"< ngưỡng {self.abstention_threshold:.2f}). Nội dung nằm ngoài phạm vi 3 văn bản luật đã nạp."
                ),
                risk_level="Ngoài phạm vi",
                explanation=(
                    "Không tìm thấy căn cứ pháp lý đủ độ tin cậy trong kho Luật Nhà ở 2023, "
                    "BLDS 2015 và BLLĐ 2019. Khuyến nghị tham vấn luật sư hoặc phòng Công tác Sinh viên."
                ),
                citations=[],
                suggested_revision="",
                hop1_chunks=hop1,
                rewritten_query=rewritten,
            )

        # Hop 2: Cross-Reference Multi-Hop Resolution
        hop2 = self.cross_ref.resolve(hop1, max_hop2_chunks=3)
        all_context_chunks = hop1 + hop2

        # Structured LLM Audit
        if self.llm_client is None:
            self.llm_client = LLMClient()

        context_str = "\n\n".join(
            f"[{'Hop 1' if i < len(hop1) else 'Hop 2 - Dẫn chiếu'}] [{c.citation}]\n{c.text}"
            for i, c in enumerate(all_context_chunks)
        )
        user_prompt = (
            f"### Căn cứ pháp lý truy hồi:\n{context_str}\n\n"
            f"### Điều khoản / Câu hỏi cần kiểm toán:\n{query}\n\n"
            "### Kết quả kiểm toán (JSON):"
        )
        raw_reply = self.llm_client.chat(
            user_prompt=user_prompt,
            system_prompt=AUDIT_SYSTEM_PROMPT,
            temperature=0.1,
            max_tokens=1024,
        )
        parsed = _extract_json_block(raw_reply)
        citations = parsed.get("citations", [])
        if isinstance(citations, str):
            citations = [citations]
        explanation = str(parsed.get("explanation", ""))
        risk_level = str(parsed.get("risk_level", "Cần thương lượng"))
        suggested_revision = str(parsed.get("suggested_revision", ""))

        # Post-generation Citation Verifier
        check = verify_citations(citations, explanation, all_context_chunks)

        return CorrectiveRAGResult(
            query=query,
            abstained=(risk_level == "Ngoài phạm vi"),
            abstention_reason="LLM xác nhận thiếu căn cứ pháp lý." if risk_level == "Ngoài phạm vi" else None,
            risk_level=risk_level,
            explanation=explanation,
            citations=citations,
            suggested_revision=suggested_revision,
            hop1_chunks=hop1,
            hop2_chunks=hop2,
            rewritten_query=rewritten,
            citation_check=check,
        )
