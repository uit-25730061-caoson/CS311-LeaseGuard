# Kiến trúc Hệ thống — LeaseGuard

## Luồng xử lý 4 tầng

```mermaid
flowchart TD
    A[Input: PDF / DOCX / Ảnh chụp] --> B[Ingestion & OCR Confidence Gate]
    B -->|Ảnh mờ: conf < τ_ocr| X1[Từ chối & Yêu cầu chụp lại]
    B -->|Đạt chuẩn| C[Clause Parser & Missing-Clause Checker]
    C --> D[Hybrid Search: BM25 + BGE-M3]
    D --> E[Reranker: bge-reranker-v2-m3]
    E --> F{Relevance Grader}
    F -->|Thấp & retry < 1| G[Query Rewrite] --> D
    F -->|Vẫn < τ_ret| X2[Retrieval Abstention Gate: Ngoài phạm vi luật]
    F -->|Đạt ngưỡng| H[LLM Auditor: Structured JSON + Trích dẫn]
    H --> I[Citation Verifier]
    I --> J[Streamlit UI + SQLite History]
```

## Các thành phần cốt lõi
1. **Dual Abstention Gate:**
   - *Gate 1 (OCR):* Bảo vệ đầu vào, chặn rác OCR trước khi đưa vào LLM.
   - *Gate 2 (Retrieval):* Bảo vệ đầu ra, tuyệt đối không bịa Điều luật khi điểm liên quan thấp hơn ngưỡng $\tau_{\text{ret}}$.
2. **Structure-Aware Legal Chunker:** Bảo toàn ngữ cảnh `Điều → Khoản → Điểm`, tránh cắt đứt câu điều kiện pháp lý.
3. **Citation Verifier:** Kiểm tra hậu kiểm — mọi số Điều/Khoản LLM sinh ra phải tồn tại trong danh sách chunk đã truy hồi.
