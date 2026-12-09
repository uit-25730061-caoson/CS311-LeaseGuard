<div align="center">

# [CS311] LeaseGuard — Trợ Lý Rà Soát Rủi Ro Hợp Đồng Cho Sinh Viên

**Đồ án Cuối kỳ — Các kỹ thuật lập trình trong Trí tuệ nhân tạo (CS311)**  
_Hệ thống rà soát rủi ro Hợp đồng Thuê trọ và Lao động cho Sinh viên bằng Corrective RAG và Cổng Từ Chối An Toàn (Dual Abstention Gate)._

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-Vector_Store-orange?style=for-the-badge)](https://www.trychroma.com/)
[![Môn học: CS311](https://img.shields.io/badge/Môn_học-CS311%20Kỹ%20thuật%20Lập%20trình%20AI-blueviolet?style=for-the-badge)](https://www.uit.edu.vn/)
[![Trường: UIT](https://img.shields.io/badge/Trường-UIT%20VNU--HCM-orange?style=for-the-badge)](https://www.uit.edu.vn/)

[English Version (README.md)](./README.md)

</div>

---

## Mục lục

- [Thông tin Môn học](#thông-tin-môn-học)
- [Mục tiêu Đồ án](#mục-tiêu-đồ-án)
- [Công nghệ sử dụng](#công-nghệ-sử-dụng)
- [Cấu trúc Dự án](#cấu-trúc-dự-án)
- [Hướng dẫn Khởi chạy](#hướng-dẫn-khởi-chạy)
- [Tài liệu & Phân hệ](#tài-liệu--phân-hệ)
- [Miễn trừ Trách nhiệm Pháp lý](#miễn-trừ-trách-nhiệm-pháp-lý)

---

## Thông tin Môn học

- **Môn học:** Các kỹ thuật lập trình trong Trí tuệ nhân tạo (CS311)
- **Lớp:** CS311.G11.CN2.TTNT
- **Trường:** Trường Đại học Công nghệ Thông tin (UIT), ĐHQG-HCM
- **Giảng viên hướng dẫn:** TS. Đặng Văn Thìn
- **Đợt báo cáo:** Chính thức — 18/01/2027

---

## Mục tiêu Đồ án

**LeaseGuard** hỗ trợ sinh viên rà soát nhanh các điều khoản bất lợi trong **Hợp đồng thuê trọ** và **Hợp đồng lao động/thực tập** trước khi ký. Hệ thống khắc phục tình trạng ảo giác số Điều luật (*citation hallucination*) của LLM thông thường bằng **Structure-Aware Legal RAG**, **Corrective RAG (CRAG)** và **Cổng Từ Chối An Toàn kép (Dual Abstention Gate)**:

1. **OCR Confidence Gate:** Tự động chặn ảnh chụp hợp đồng mờ/nhiễu dưới ngưỡng $\tau_{\text{ocr}}$ và yêu cầu chụp lại thay vì đoán nội dung.
2. **Structure-Aware Legal Chunking:** Phân mảnh 3 văn bản luật cốt lõi (*Luật Nhà ở 2023*, *BLDS 2015*, *BLLĐ 2019*) đúng theo cây **Điều → Khoản → Điểm** kèm metadata trích dẫn chính xác.
3. **Cross-Reference Multi-Hop Corrective RAG + Retrieval Abstention Gate:** Kết hợp Hybrid Search (BM25 + `BGE-M3`), Cross-Encoder Reranking (`bge-reranker-v2-m3`), Relevance Grader (tự viết lại truy vấn nếu độ liên quan thấp), **Bộ giải dẫn chiếu chéo Multi-Hop** (tự động truy hồi điều luật được dẫn chiếu như *Điều 170* từ *Điều 172*) và từ chối kết luận khi dưới ngưỡng hiệu chỉnh $\tau_{\text{ret}}$.
4. **Kiểm toán Điều khoản & Kiểm tra Thiếu mục:** Xuất JSON phân mức rủi ro (`An toàn` / `Cần thương lượng` / `Rủi ro cao`), kiểm chứng trích dẫn nguyên văn và cảnh báo các điều khoản bắt buộc bị thiếu (cọc, báo trước, giá điện/nước, thử việc).
5. **Đánh giá 7 nhóm kịch bản & Ablation 4 tầng:** Hiệu chỉnh ngưỡng $\tau_{\text{ocr}}, \tau_{\text{ret}}$ (Precision–Recall sweep) và so sánh *No-RAG → Naive RAG → Hybrid+Rerank → Full LeaseGuard* trên 3 LLM FPT Cloud (`Llama-3.3-70B`, `Qwen3-32B`, `gemma-3-27b-it`).

> **Tài liệu đầy đủ:** Xem **[Báo cáo Thiết kế Dự án (PDR)](./docs/project-overview-pdr.md)** và **[Kiến trúc Hệ thống](./docs/system-architecture.md)**.

---

## Công nghệ sử dụng

| Danh mục | Công nghệ |
| :--- | :--- |
| **LLM Inference** | FPT Cloud API (`Llama-3.3-70B-Instruct`, `Qwen3-32B`, `gemma-3-27b-it`), OpenAI SDK |
| **RAG & Truy hồi** | `BAAI/bge-m3`, `BAAI/bge-reranker-v2-m3`, ChromaDB, `rank-bm25` |
| **Đọc tài liệu & OCR** | PyMuPDF (`fitz`), `python-docx`, EasyOCR / PaddleOCR |
| **Giao diện & Lưu trữ** | Streamlit, SQLite |
| **Kiểm thử & Đánh giá** | Pytest, Scikit-Learn, Pandas |

---

## Cấu trúc Dự án

```text
leaseguard/
├── README.md                       # Tổng quan tiếng Anh
├── README-vi.md                    # Tổng quan tiếng Việt (tệp này)
├── requirements.txt                # Thư viện Python
├── .env.example                    # Mẫu biến môi trường & ngưỡng cổng an toàn
├── .gitignore
│
├── docs/                           # Trung tâm tài liệu (PDR, Kiến trúc, Lộ trình, Báo cáo)
├── data/                           # Dữ liệu (luật gốc, chunks đã xử lý, hợp đồng mẫu)
├── notebooks/                      # Jupyter Notebooks EDA & thử nghiệm
│
├── src/                            # Gói mã nguồn AI cốt lõi
│   ├── config.py                   # Cấu hình tập trung & ngưỡng hệ thống
│   ├── llm/client.py               # Wrapper gọi FPT Cloud API
│   ├── ingestion/                  # Đọc PDF/DOCX/OCR + OCR Confidence Gate
│   ├── rag/chunker.py              # Bộ tách luật theo Điều/Khoản
│   └── audit/                      # Kiểm toán điều khoản, kiểm tra thiếu mục, xác thực trích dẫn
│
├── eval/                           # Bộ kiểm thử 7 nhóm & Ablation Study
├── app/                            # Giao diện demo Streamlit
└── tests/                          # Bộ Unit Test (pytest)
```

---

## Hướng dẫn Khởi chạy

```powershell
git clone https://github.com/uit-25730061-caoson/CS311-LeaseGuard.git
cd CS311-LeaseGuard

python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

copy .env.example .env
# Điền FPT_API_KEY vào file .env
pytest -q
```

---

## Tài liệu & Phân hệ

- [Trung tâm Tài liệu (`docs/`)](./docs/README.md) — PDR, Kiến trúc Hệ thống, Lộ trình Agile, Chuẩn Code
- [Mã nguồn Lõi (`src/`)](./src/README.md) — Ingestion, Legal RAG, Contract Auditing
- [Dữ liệu (`data/`)](./data/README.md) — Kho văn bản luật & bộ hợp đồng test
- [Đánh giá (`eval/`)](./eval/README.md) — 7 nhóm kiểm thử & Ablation Study
- [Giao diện Demo (`app/`)](./app/README.md) — Ứng dụng Streamlit

---

## Miễn trừ Trách nhiệm Pháp lý

LeaseGuard là sản phẩm nghiên cứu/ứng dụng môn học hỗ trợ rà soát sơ bộ dựa trên văn bản pháp luật tham chiếu, **không thay thế** tư vấn pháp lý chính thức.
