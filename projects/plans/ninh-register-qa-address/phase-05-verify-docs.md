# Phase 5: Kiểm thử và tài liệu

Status: Pending

## Requirements

- Chạy trọn luồng: admin tạo câu hỏi, người dùng nộp đơn kèm địa chỉ và câu trả lời, admin xem đơn, duyệt như cũ; email và SLA vẫn đúng.
- Tài liệu API và trạng thái plan được cập nhật.

## Steps

1. Chạy test backend liên quan (billing, tenancy) và test web đã thêm; ghi số lượng thật.
2. Chạy end-to-end trên môi trường local (rebuild backend, migration V71 áp dụng thành công).
3. Kiểm tra đơn cũ vẫn mở được; duyệt và từ chối đơn mới không bị ảnh hưởng.
4. Cập nhật tài liệu API (nếu có) và trạng thái từng phase trong `plan.md`.

## Quality/Testing State

- [ ] Backend tests: [kết quả]
- [ ] Web tests, lint, typecheck: [kết quả]
- [ ] Luồng thủ công: [kết quả]
