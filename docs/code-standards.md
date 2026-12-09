# Tiêu chuẩn Code & Quy trình Git (Code Standards)

## 1. Bảo mật & Biến môi trường
- Tuyệt đối **không** hardcode API key (`FPT_API_KEY`) trong mã nguồn hoặc notebook.
- Mọi khóa bí mật đọc qua `src/config.py` từ file `.env` (đã nằm trong `.gitignore`).

## 2. Quy ước Commit (Conventional Commits)
- `feat:` thêm tính năng/module mới (vd: `feat(rag): add hybrid BM25 + BGE-M3 retriever`)
- `fix:` sửa lỗi
- `docs:` cập nhật tài liệu, báo cáo
- `test:` thêm/cập nhật unit test hoặc bộ eval
- `chore:` cấu hình, dọn dẹp repo

## 3. Kiểm thử & Tái lập
- Mỗi module lõi trong `src/` phải có unit test tương ứng trong `tests/`.
- Chạy `pytest -q` trước khi commit.
