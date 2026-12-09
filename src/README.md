# Core Package (`src/`)

- `config.py`: Đọc cấu hình môi trường và ngưỡng Dual Abstention Gate.
- `llm/client.py`: Wrapper gọi FPT Cloud OpenAI-compatible API.
- `ingestion/`: Đọc PDF/DOCX/Ảnh và áp dụng OCR Confidence Gate (Sprint 2).
- `rag/`: Legal Chunker (Điều–Khoản), Hybrid Retriever (BM25 + BGE-M3), Reranker, Corrective RAG Grader & Retrieval Abstention Gate.
- `audit/`: Clause Parser, Missing-Clause Checker, Structured JSON Risk Auditor và Citation Verifier.
