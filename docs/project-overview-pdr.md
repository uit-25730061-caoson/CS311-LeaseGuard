# Project Design Report (PDR) — LeaseGuard

## 1. Bối cảnh & Bài toán
Sinh viên khi ký hợp đồng thuê trọ hoặc hợp đồng lao động/thực tập thường đối mặt với các điều khoản bất lợi (mất cọc vô điều kiện, giữ giấy tờ tùy thân, phạt đơn phương chấm dứt không hợp lý, giá điện/nước không rõ ràng, thiếu điều khoản bắt buộc). Việc dùng LLM thông thường dễ sinh ảo giác số Điều luật hoặc cắt văn bản luật sai cấu trúc.

## 2. Phạm vi Hệ thống
- **Đối tượng hợp đồng:** Hợp đồng Thuê trọ & Hợp đồng Lao động/Thực tập cho Sinh viên tại Việt Nam.
- **Kho văn bản pháp lý tham chiếu (3 nguồn chuẩn):**
  1. Luật Nhà ở 2023 (Chương Hợp đồng về nhà ở / thuê nhà ở).
  2. Bộ luật Dân sự 2015 (Đặt cọc — Điều 328; Hợp đồng thuê tài sản — Điều 472–482).
  3. Bộ luật Lao động 2019 (Hành vi bị nghiêm cấm giữ giấy tờ — Điều 17; Thử việc — Điều 24–27; Đơn phương chấm dứt — Điều 35–36).

## 3. Tiêu chí Nghiệm thu (Success Metrics)
| Tiêu chí | Mục tiêu | Cách đo |
| :--- | :---: | :--- |
| F1 phát hiện điều khoản rủi ro | $\ge 85\%$ | Bộ 15–20 hợp đồng test cài bẫy |
| Citation Faithfulness (không bịa Điều luật) | $\ge 95\%$ | Citation Verifier + kiểm tra thủ công |
| Abstention Precision (ngoài phạm vi / ảnh mờ) | $\ge 90\%$ | Bộ câu hỏi ngoài phạm vi & ảnh nhiễu |
| Độ trễ trung bình mỗi điều khoản | Hợp lý cho demo | Log thời gian API + retrieval |
