# Phase 2: Gửi đơn: địa chỉ, câu trả lời, endpoint công khai

Status: Completed

## Requirements

- `GET /api/v1/applications/questions` (công khai) trả các câu đang bật, đúng thứ tự, kèm `required`.
- Danh mục tỉnh/phường công khai cho form đăng ký, tái dùng `VietnamLocationService`.
- `POST /api/v1/applications` nhận thêm `provinceCode`, `wardCode`, `address` và `answers[{questionId, answer}]`; `GET /applications/questions` trả cả `questionType`, `minValue`, `maxValue`.
- Từ chối khi thiếu địa chỉ, cặp tỉnh/phường sai, thiếu câu bắt buộc, câu hỏi không tồn tại hoặc đã tắt, trả lời quá dài, hoặc sai kiểu (số không phải số nguyên, năm ngoài 1900 đến năm hiện tại, URL không hợp lệ, vượt min/max).
- Quy tắc kiểm tra nằm ở server (nguồn đúng); form chỉ kiểm tra trước để báo lỗi nhanh.
- Địa chỉ lưu vào các cột sẵn có của `Organization`; câu trả lời lưu vào cột JSONB `application_answers` kèm snapshot. Email, SLA và sự kiện `TenantApplicationSubmittedEvent` giữ nguyên.

## Design Constraints

- `SecurityConfig.PUBLIC_PATHS` khớp chính xác; chỉ thêm đúng đường dẫn đọc cần thiết (không dùng `/**` rộng).
- Endpoint công khai chỉ GET, có rate-limit như `/applications`; danh mục địa lý đã được cache ở service.
- Ghi đơn và câu trả lời trong cùng một transaction (`submit` đã `@Transactional`).
- Thông điệp lỗi qua `BillingConstants`; mã lỗi ổn định để web nhánh theo `error.code`.

## Related files

- `identity/internal/config/SecurityConfig.java`
- `billing/internal/controller/TenantApplicationController.java`, `SubmitApplicationRequest.java`, `TenantApplicationService.java`
- `tenancy/internal/controller/` (controller công khai cho danh mục địa lý), `OrganizationLifecycleService.submitApplication`, `TenancyService`
- `TenantApplicationResponse.java`, `TenantApplicationMapper.java` (thêm địa chỉ và `answers`)

## Steps

1. Controller công khai cho danh mục địa lý (chỉ đọc) và thêm đường dẫn vào `PUBLIC_PATHS`.
2. `GET /applications/questions` và DTO công khai (không lộ trường nội bộ).
3. Mở rộng `SubmitApplicationRequest` (địa chỉ, `answers`), validate bằng `VietnamLocationService.resolve` và `ApplicationQuestionService`.
4. Lưu địa chỉ vào organization, câu trả lời (JSONB) kèm snapshot; mở rộng `TenantApplicationResponse` (đơn cũ trả giá trị rỗng).
5. Giữ nguyên các kiểm tra trùng tên, code, mã số thuế, email đang chờ.

## Quality/Testing State

- Test: nộp hợp lệ; thiếu địa chỉ; tỉnh/phường không khớp; thiếu câu bắt buộc; câu hỏi đã tắt; câu trả lời quá dài; sai kiểu cho từng loại (số âm, năm 1800, năm tương lai, URL thiếu http, chữ trong ô số); nhà cung cấp địa lý lỗi.
- Test `PUBLIC_PATHS`: hai GET mới truy cập được khi chưa đăng nhập; các method khác vẫn bị chặn.
- Đơn cũ vẫn đọc được qua `get` và `list` (địa chỉ và câu trả lời rỗng).
- Kết quả: `ApplicationAnswerServiceTest` 11 test đạt (năm, số, link, độ dài, thiếu câu bắt buộc, câu không còn hoạt động); `TenantApplicationServiceTest` 19 test đạt (thêm: lưu địa chỉ đã cắt khoảng trắng và địa chỉ đã tra, câu trả lời sai và địa chỉ sai không lưu gì).
- Kiểm tra trên backend thật: `GET /applications/questions` và `GET /public/locations/vietnam/provinces` truy cập được khi chưa đăng nhập; thiếu địa chỉ trả 400, thiếu câu bắt buộc và năm 2027 trả 422 kèm `questionId` và `reason`; một đơn hợp lệ được lưu đúng (địa chỉ, tên tỉnh/phường, 6 câu trả lời JSONB). Đã xóa đơn thử và thông báo phát sinh.
- Chưa có test tự động riêng cho danh sách `PUBLIC_PATHS` mới (đã kiểm tra thủ công bằng curl).
