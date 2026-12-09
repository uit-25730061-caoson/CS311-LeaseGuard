# Dữ liệu Dự án (`data/`)

## Cấu trúc
- `raw/`: Chứa 3 văn bản pháp luật gốc dạng `.txt` (UTF-8) tải từ nguồn chính thống:
  1. `luat_nha_o_2023.txt`
  2. `blds_2015.txt`
  3. `blld_2019.txt`
- `processed/`: Chứa file chunks đã tách theo Điều–Khoản (`legal_chunks.jsonl`) và bộ checklist điều khoản bắt buộc (`mandatory_clauses.json`).
- `sample_contracts/`: Chứa bộ 15–20 hợp đồng mẫu (hợp đồng chuẩn, hợp đồng cài bẫy rủi ro, hợp đồng thiếu điều khoản) phục vụ demo và đánh giá.
- `vector_store/`: Thư mục ChromaDB cục bộ (được bỏ qua trong `.gitignore`, sinh tự động bằng script indexing).
