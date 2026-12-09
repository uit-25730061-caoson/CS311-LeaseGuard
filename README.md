<div align="center">

# [CS311] LeaseGuard — Student Contract Risk Auditing System

**Final Course Project — AI Programming Techniques (CS311)**  
_Corrective RAG & Dual Abstention Gate for Vietnamese Rental and Student Labor Contract Risk Auditing._

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-Vector_Store-orange?style=for-the-badge)](https://www.trychroma.com/)
[![Course: CS311](https://img.shields.io/badge/Course-CS311%20AI%20Programming-blueviolet?style=for-the-badge)](https://www.uit.edu.vn/)
[![University: UIT](https://img.shields.io/badge/University-UIT%20VNU--HCM-orange?style=for-the-badge)](https://www.uit.edu.vn/)

[Tiếng Việt (README-vi.md)](./README-vi.md)

</div>

---

## Table of Contents

- [Course Information](#course-information)
- [Project Objectives](#project-objectives)
- [Technologies Used](#technologies-used)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Documentation & Subsystems](#documentation--subsystems)
- [Legal Disclaimer](#legal-disclaimer)

---

## Course Information

- **Course:** AI Programming Techniques (CS311 — *Các kỹ thuật lập trình trong Trí tuệ nhân tạo*)
- **Class:** CS311.G11.CN2.TTNT
- **Institution:** University of Information Technology (UIT), VNU-HCM
- **Instructor:** Dr. Đặng Văn Thìn
- **Presentation Batch:** Official Batch — 18/01/2027

---

## Project Objectives

**LeaseGuard** helps university students inspect Vietnamese rental (*hợp đồng thuê trọ*) and part-time/internship labor contracts (*hợp đồng lao động/thực tập*) clause by clause before signing. Instead of naive prompting that risks fabricating legal articles, LeaseGuard combines **Structure-Aware Legal RAG**, **Corrective RAG (CRAG)**, and a **Dual Abstention Gate**:

1. **OCR Confidence Gate:** Blocks blurry/noisy contract scans below `OCR_CONFIDENCE_THRESHOLD` ($\tau_{\text{ocr}}$) and requests a clearer capture.
2. **Structure-Aware Legal Indexing:** Chunks Vietnamese statutes (*Luật Nhà ở 2023*, *BLDS 2015*, *BLLĐ 2019*) strictly by **Điều → Khoản → Điểm** with exact citation metadata.
3. **Cross-Reference Multi-Hop Corrective RAG + Retrieval Abstention Gate:** Combines Hybrid Search (BM25 + `BGE-M3`), Cross-Encoder Reranking (`bge-reranker-v2-m3`), a Relevance Grader (query rewrite on low relevance), a **Cross-Reference Multi-Hop Resolver** (automatically fetching referenced articles such as *Điều 170* from *Điều 172*), and abstains when evidence falls below calibrated $\tau_{\text{ret}}$.
4. **Clause Auditing & Missing-Clause Check:** Outputs structured JSON risk labels (`Safe` / `Negotiate` / `High Risk`), verbatim legal citations verified against retrieved chunks, and flags missing mandatory clauses.
5. **7-Suite Pre-Production Evaluation & 4-Tier Ablation:** Runs Threshold Calibration ($\tau_{\text{ocr}}, \tau_{\text{ret}}$) and benchmarks *No-RAG → Naive RAG → Hybrid+Rerank → Full LeaseGuard* across 3 FPT Cloud LLMs (`Llama-3.3-70B`, `Qwen3-32B`, `gemma-3-27b-it`).

> **Full Design & Architecture:** See **[Project Design Report (PDR)](./docs/project-overview-pdr.md)** and **[System Architecture](./docs/system-architecture.md)**.

---

## Technologies Used

| Category | Technologies |
| :--- | :--- |
| **LLM Inference** | FPT Cloud API (`Llama-3.3-70B-Instruct`, `Qwen3-32B`, `gemma-3-27b-it`), OpenAI SDK |
| **RAG & Search** | `BAAI/bge-m3`, `BAAI/bge-reranker-v2-m3`, ChromaDB, `rank-bm25` |
| **Document & OCR** | PyMuPDF (`fitz`), `python-docx`, EasyOCR / PaddleOCR |
| **Demo UI & Storage** | Streamlit, SQLite |
| **Evaluation & QA** | Pytest, Scikit-Learn, Pandas |

---

## Project Structure

```text
leaseguard/
├── README.md                       # English overview (this file)
├── README-vi.md                    # Vietnamese overview
├── requirements.txt                # Python dependencies
├── .env.example                    # Environment & threshold template
├── .gitignore
│
├── docs/                           # Project Documentation Hub (PDR, Architecture, Roadmap, Report)
├── data/                           # Datasets (raw statutes, processed chunks, sample contracts)
├── notebooks/                      # Jupyter Notebooks for EDA & prototyping
│
├── src/                            # Core AI Engineering Package
│   ├── config.py                   # Centralized settings & thresholds
│   ├── llm/client.py               # FPT Cloud OpenAI-compatible wrapper
│   ├── ingestion/                  # PDF/DOCX/OCR loaders + OCR Confidence Gate
│   ├── rag/chunker.py              # Structure-Aware Điều/Khoản legal chunker
│   └── audit/                      # Clause Auditor, Missing-Clause Check, Citation Verifier
│
├── eval/                           # 7-Suite Pre-Production Evaluation & Ablation Study
├── app/                            # Streamlit interactive demo UI
└── tests/                          # Pytest unit & regression test suite
```

---

## Getting Started

### 1. Prerequisites
- **Python 3.10+**
- **Git**
- **FPT Cloud API Key** (or any OpenAI-compatible endpoint)

### 2. Installation
```bash
git clone https://github.com/uit-25730061-caoson/CS311-LeaseGuard.git
cd CS311-LeaseGuard

python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

copy .env.example .env
# Fill in FPT_API_KEY in .env
```

### 3. Verify Setup
```bash
pytest -q
```

---

## Documentation & Subsystems

- [Documentation Hub](./docs/README.md) — PDR, System Architecture, Roadmap, Code Standards
- [Core Package (`src/`)](./src/README.md) — Ingestion, Legal RAG, Contract Auditing
- [Data Specification (`data/`)](./data/README.md) — Legal corpus & contract test sets
- [Evaluation Suite (`eval/`)](./eval/README.md) — 7-suite testing & ablation scripts
- [Demo App (`app/`)](./app/README.md) — Streamlit interface

---

## Legal Disclaimer

LeaseGuard is an academic AI engineering prototype for preliminary clause screening against indexed Vietnamese statutes. It does **not** constitute formal legal advice.
