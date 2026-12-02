# Phase 1: Dữ liệu và quản trị câu hỏi (API)

Status: Completed

## Requirements

- Admin nền tảng tạo, sửa, bật/tắt, sắp xếp, xóa mềm câu hỏi sàng lọc; mỗi câu có cờ `required`.
- Câu trả lời của đơn lưu trong cột JSONB kèm **snapshot** nội dung câu hỏi (VI và EN) và cờ bắt buộc lúc nộp.
- Mỗi câu có **kiểu** để kiểm tra định dạng: `TEXT` (ngắn), `LONG_TEXT`, `NUMBER` (số nguyên, có thể giới hạn min/max), `YEAR` (từ 1900 đến năm hiện tại), `URL` (http/https hợp lệ).
- Nội dung câu hỏi song ngữ: cả `prompt_vi` và `prompt_en` bắt buộc.
- Có bộ câu hỏi gợi ý sẵn khi chạy migration (admin sửa được).

## Design Constraints

- Bảng riêng (không dùng `platform_settings`, giới hạn 255 ký tự).
- Migration Flyway `V71__application_questions.sql`; không sửa migration cũ.
- Đặt trong module `billing` (nơi có `TenantApplicationService`); ranh giới module giữ qua service, không truy cập repository chéo module.
- Quyền: `PlatformOperation.APPLICATION_REVIEW` cho ghi, `APPLICATION_READ` cho đọc; không tạo quyền mới nếu không cần.

## Related files

- `pte-api/app/src/main/resources/db/migration/V71__application_questions.sql` (mới)
- `billing/domain/ApplicationQuestion.java` (mới), `Organization` (thêm cột JSONB `application_answers`)
- `billing/internal/repository/ApplicationQuestionRepository.java` (mới)
- `billing/internal/service/ApplicationQuestionService.java`, controller admin, DTO, `BillingConstants` (thông điệp lỗi)

## Steps

1. Migration: bảng `application_questions(id, public_id, created_at, updated_at, deleted, prompt_vi varchar(500), prompt_en varchar(500), question_type varchar(16), min_value int null, max_value int null, required boolean, active boolean, sort_order int)`;
   cột `organizations.application_answers jsonb` (NULL với đơn cũ), mỗi phần tử `{questionId, promptVi, promptEn, questionType, required, answer}`.
   Seed 6 câu gợi ý bằng `WHERE NOT EXISTS` (xem mục Câu hỏi seed bên dưới).
2. Entity, repository, service CRUD; sắp xếp theo `sort_order`; xóa mềm không ảnh hưởng đơn cũ (đã có snapshot).
3. Controller `/api/v1/admin/application-questions` (GET, POST, PUT, sắp xếp, DELETE) kiểm tra quyền và ghi `AuditLogService` như các thao tác duyệt đơn.
4. Validation: `prompt_vi` và `prompt_en` bắt buộc, tối đa 500 mỗi cột; giới hạn số câu đang bật (ví dụ 10) để form không quá dài.

## Quality/Testing State

- Unit test service: tạo, sửa, bật/tắt, sắp xếp, giới hạn số câu, xóa mềm.
- Test controller và quyền (không đủ quyền thì 403).
- Kết quả: `ApplicationQuestionServiceTest` 13 test đạt (tạo, giới hạn 10 câu đang bật, khoảng min/max, sửa, đổi thứ tự kể cả sort order trùng, xóa mềm, danh sách công khai).
- Migration V71 áp dụng thành công trên DB local (Flyway: now at version v71); 6 câu seed có mặt.
- Chưa có test controller/quyền riêng cho `AdminApplicationQuestionController` (quyền `PLATFORM_ADMIN` chạy qua `@PreAuthorize`; đã kiểm tra thủ công: chưa đăng nhập gọi thì 401, admin dùng được từ vendor-web).

## Câu hỏi seed (gợi ý, thầy chưa chốt)

| # | Tiếng Việt | English | Kiểu | Bắt buộc |
|---|---|---|---|---|
| 1 | Tổ chức của bạn được thành lập vào năm nào? | What year was your organization founded? | YEAR | Có |
| 2 | Tổ chức hoạt động chính trong lĩnh vực nào? (ví dụ: trung tâm luyện thi, trường học, doanh nghiệp đào tạo) | What is your organization's main field of activity? (for example: test-prep center, school, training company) | TEXT | Có |
| 3 | Hiện tổ chức có khoảng bao nhiêu học viên? | Roughly how many learners does your organization have today? | NUMBER (≥ 0) | Có |
| 4 | Bạn dự định dùng nền tảng để làm gì? | What do you plan to use the platform for? | LONG_TEXT | Có |
| 5 | Vai trò của bạn trong tổ chức là gì? | What is your role in the organization? | TEXT | Có |
| 6 | Tổ chức có website hoặc trang mạng xã hội không? Vui lòng gửi đường dẫn. | Does your organization have a website or social media page? Please share the link. | URL | Không |
