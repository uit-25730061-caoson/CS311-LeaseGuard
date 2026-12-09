# Lộ trình Dự án (Agile 5 Sprint)

**Thời gian:** 09/12/2026 → 18/01/2027 (Báo cáo chính thức CS311)

| Sprint | Thời gian | Trạng thái | Mục tiêu chính |
| :--- | :--- | :---: | :--- |
| **Sprint 1** | 09/12 – 15/12 | ✅ Done | Khởi tạo repo, kho luật cốt lõi (59 chunks), Legal Chunker + Hybrid Search (BM25 + Semantic RRF) + Naive RAG baseline + pytest |
| **Sprint 2** | 16/12 – 22/12 | ✅ Done | Ingestion (PDF/DOCX/OCR + OCR Gate), Clause Parser, Missing-Clause Check, **Cross-Reference Multi-Hop Resolver**, Corrective RAG + Retrieval Abstention Gate + Citation Verifier |
| **Sprint 3** | 23/12 – 29/12 | 🟡 Next | Mở rộng kho luật lên ~300–500+ chunks (bật BGE-M3 + Reranker) + Giao diện Demo Streamlit (tô màu Đỏ/Vàng/Xanh + trích dẫn Hop 1/Hop 2 + chat + lưu SQLite) |
| **Sprint 4** | 30/12 – 07/01 | ⬜ Planned | Bộ test 100–120 cases theo 7 nhóm kiểm thử, **Threshold Calibration** (Precision–Recall theo $\tau_{\text{ocr}}, \tau_{\text{ret}}$) và **Ablation Study 4 tầng** (No-RAG → Naive RAG → Hybrid+Rerank → Full LeaseGuard) trên 3 LLM FPT Cloud |
| **Sprint 5** | 08/01 – 17/01 | ⬜ Planned | Hoàn thiện cuốn báo cáo, 15–20 slides `pptx`, rà soát GitHub & tập duyệt demo 15 phút |
