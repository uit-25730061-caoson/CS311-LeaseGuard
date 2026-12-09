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
    F -->|Đạt ngưỡng| M[Cross-Reference Multi-Hop Resolver: Hop 2]
    M --> H[LLM Auditor: Structured JSON + Trích dẫn]
    H --> I[Citation Verifier]
    I --> J[Streamlit UI + SQLite History]
```

## Các thành phần cốt lõi
1. **Dual Abstention Gate (Calibrated via Precision-Recall Sweep):**
   - *Gate 1 (OCR):* Bảo vệ đầu vào, chặn rác OCR dưới ngưỡng $\tau_{\text{ocr}}$ trước khi đưa vào LLM.
   - *Gate 2 (Retrieval):* Bảo vệ đầu ra, tuyệt đối không bịa Điều luật khi điểm liên quan thấp hơn ngưỡng $\tau_{\text{ret}}$ (được hiệu chỉnh bằng thực nghiệm).
2. **Structure-Aware Legal Chunker:** Bảo toàn ngữ cảnh `Điều → Khoản → Điểm` trên kho luật mở rộng (~300–500+ chunks).
3. **Cross-Reference Multi-Hop Resolver (Agentic Graph Hop):** Tự động phát hiện dẫn chiếu chéo trong điều luật truy hồi (vd: *Khoản 2 Điều 172 Luật Nhà ở* dẫn chiếu *Khoản 2 Điều 170*; *Điều 102 BLLĐ* dẫn chiếu *Điều 129*) và truy hồi tự động vòng 2 trước khi kiểm toán.
4. **Citation Verifier:** Kiểm tra hậu kiểm — mọi số Điều/Khoản LLM sinh ra phải tồn tại trong danh sách chunk đã truy hồi (Hop 1 + Hop 2).
