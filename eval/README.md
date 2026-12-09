# Evaluation & Ablation Suite (`eval/`)

Chứa bộ kịch bản đánh giá theo **7 nhóm kiểm thử trước Production** (CS311 `FULL_RAG`):
1. Chất lượng truy hồi (Recall@k, MRR)
2. Ảo giác trích dẫn (Citation Faithfulness)
3. Từ chối ngoài phạm vi & ảnh mờ (Dual Abstention Precision/Recall)
4. Chống tấn công Prompt Injection
5. Tính đầy đủ (Missing-Clause Detection F1)
6. Lạm dụng độc hại & rò rỉ thông tin
7. Độ trễ (P95 Latency) & chi phí mỗi hợp đồng

Đồng thời chạy bảng **Ablation Study**: `Naive RAG` vs. `Hybrid + Rerank` vs. `Corrective RAG + Dual Abstention Gate`.
