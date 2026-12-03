# Phase 5: Kiểm thử và tài liệu

Status: Completed

## Requirements

- Chạy trọn luồng: admin tạo câu hỏi, người dùng nộp đơn kèm địa chỉ và câu trả lời, admin xem đơn, duyệt như cũ; email và SLA vẫn đúng.
- Tài liệu API và trạng thái plan được cập nhật.

## Steps

1. Chạy test backend liên quan (billing, tenancy) và test web đã thêm; ghi số lượng thật.
2. Chạy end-to-end trên môi trường local (rebuild backend, migration V71 áp dụng thành công).
3. Kiểm tra đơn cũ vẫn mở được; duyệt và từ chối đơn mới không bị ảnh hưởng.
4. Cập nhật tài liệu API (nếu có) và trạng thái từng phase trong `plan.md`.

## Quality/Testing State

- [x] Backend: chạy rộng `billing`, `tenancy`, `identity`, `shared`: 940 test, 3 lỗi, 24 bỏ qua. Cả 3 lỗi nằm ở `BillingOverviewQueriesTest` (cờ sắp hết hạn của gói) và lỗi y hệt trên bản `origin/dev` sạch, nên không do thay đổi này.
- [x] Web: tenant-web 1223/1223 test đạt; vendor-web 1057/1058 (`perf.test.ts` chỉ lỗi khi máy đang tải); `tsc` sạch ở tenant-web, vendor-web, api-client; `eslint` sạch ở các thư mục đã sửa.
- [x] Luồng thủ công: admin cấu hình câu hỏi, người dùng nộp đơn (qua API), admin xem đơn. Email xác nhận và SLA không đổi (đơn thử vẫn tạo thông báo và hiện SLA 72 giờ).
- Không có tài liệu API riêng cần cập nhật (không tìm thấy tài liệu nhắc `/api/v1/applications`).
- Vòng test cuối (ck:test): duyệt một đơn mới có địa chỉ và câu trả lời thành công (tạo tài khoản host, trang chi tiết vẫn hiện dữ liệu), từ chối cũng đạt; đã dọn người dùng, vai trò, nhật ký, thông báo và tổ chức thử (số liệu về đúng mức ban đầu).
- Sửa thêm: `TenantApplicationReviewPostgresIntegrationTest` (test Postgres bật theo yêu cầu) thiếu bean `ApplicationAnswerService` sau khi `TenantApplicationService` có thêm phụ thuộc; đã thêm bean giả. Test này chưa chạy được vì cần DB riêng (`lifecycle.test.db.url`), chỉ biên dịch được.
- Chưa commit: mọi thay đổi còn ở working tree.
