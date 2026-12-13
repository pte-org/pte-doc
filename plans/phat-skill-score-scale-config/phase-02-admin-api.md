# Phase 2: API admin

## Mục tiêu

API cho trình ghép khối. Frontend không tự phân tích hay tính điểm để quyết định: backend là nguồn đúng.

## Cần đọc trước

- `.../scoring/internal/rubric/controller/RubricVersionController.java`, `workflow/dto/`
- `API_RESPONSE_SETUP.md`, `COMMON_EXCEPTION_SETUP.md`
- Phase 0, phase 1

## Các bước

1. Controller tại `/api/v1/skill-score-formulas`, quyền như rubric:
   - `GET /` danh sách (lọc trạng thái, tìm theo số phiên bản), `GET /{publicId}`
   - `POST /` tạo nháp từ ACTIVE; `PUT /{publicId}` `{blocks, rounding, lockVersion}`
   - `PATCH /{publicId}/status` `{target, reason, expectedActiveVersionPublicId}`
   - `POST /preview` `{blocks, rounding}` → `{valid, errors[{blockPath, code}], expression, scaleMin, scaleMax}`; không ghi gì
2. Response danh sách, chi tiết và `GET /active` kèm chuỗi công thức và `scaleMin`/`scaleMax` (trọng số danh nghĩa `w = 100`).
3. **Đọc công thức ACTIVE cho tenant** (dùng bởi trang "Về PTE", đề xuất g): `GET /active` và `POST /active/evaluate` cho người dùng đã đăng nhập. Kiểm tra trước xem trang đó có cần đăng nhập không.
4. Mã lỗi theo chuẩn dự án; 409 cho `lockVersion` cũ và kích hoạt chồng; giới hạn kích thước request.

## Test

Phân quyền (vai trò tenant không vào được API quản trị); đi hết vòng đời; request cố tình sai cấu trúc gửi thẳng vào API bị từ chối đúng mã; `preview` khớp evaluator.

## Hoàn thành khi

Vòng đời chạy trọn qua HTTP trong test.

## Execution Log

2026-12-12. Đã làm: hai controller (`reporting/internal/controller`), DTO (`reporting/internal/formula/dto`), service soạn nháp / duyệt / đọc / tính thử, giới hạn body 32 KB, mở công khai hai đường `active`.

### API (phase 4 và 5 dùng)
- `GET /api/v1/skill-score-formulas?status=&versionNo=` (mới nhất trước, không phân trang), `GET /{publicId}`
- `POST /` (tạo nháp từ ACTIVE), `PUT /{publicId}` `{blocks, rounding, lockVersion}`, `DELETE /{publicId}` (xóa nháp)
- `PATCH /{publicId}/status` `{target: PENDING|ACTIVE|REJECTED, reason, expectedActiveVersionPublicId, lockVersion}`
- `POST /preview` `{blocks, rounding}` → `{valid, errors[{blockPath, code}], expression, scaleMin, scaleMax}`
- Công khai: `GET /active`; `POST /active/evaluate` `{skills: [{skill, terms: [{taskType, weight, average}]}]}` (đúng 4 kỹ năng) → điểm, thang, từng Σ cho mỗi kỹ năng và Overall
- Lưu công thức sai → `400 SKILL_FORMULA_INVALID`, `data` là danh sách `{blockPath, code}`

### Khác plan
- Thêm xóa nháp (người dùng yêu cầu). Chỉ xóa được DRAFT; xóa mềm nên số phiên bản không dùng lại; có ghi audit.
- Kích hoạt bắt buộc thêm `lockVersion` của bản đang duyệt: bản bị từ chối, sửa rồi gửi lại thì người duyệt đang mở màn hình cũ không kích hoạt nhầm được.
- "Về PTE" là trang công khai, nên `active` và `active/evaluate` không cần đăng nhập (sửa `SecurityConfig` của `identity`).
- `FormulaError.path` đổi tên thành `blockPath`.
- `SkillFormulaLifecycleService` tách thành `SkillFormulaDraftService` và `SkillFormulaApprovalService` (quy tắc tối đa 5 method công khai).

### Cần nhớ cho phase 5
- Trang "Về PTE" phải gọi hai API công khai **không kèm header Authorization**: token hết hạn vẫn bị trả `401` dù đường dẫn công khai.

### Errors Encountered
- Compile test lỗi: `SkillFormulaLifecycleIT` còn gọi service cũ.
- Hai test `*IT` không khởi tạo được context: `identityService` bị bọc proxy theo interface.

### Root Cause
- File test chưa được ghi đè (công cụ ghi file từ chối vì chưa đọc lại file).
- `@EnableTransactionManagement` mặc định tạo JDK proxy; Spring Boot thật dùng class proxy.

### Resolution
- Ghi lại file test; thêm `proxyTargetClass = true` trong context của test.

### Test Results After Fix
- `./mvnw -o -q test` (JDK 21, xóa `app/target/surefire-reports` trước) → thoát 0; tổng các file report: 6260 test, 0 fail, 0 error, 106 skip.
- Test `*IT` chạy riêng bằng `-Dtest=...` (cùng phạm vi reporting, identity config, kiến trúc): 167 test, 0 fail; trong đó `SkillFormulaApiIT` 3, `SkillFormulaLifecycleIT` 6.
- Chưa khởi động cả ứng dụng: không có test nào boot toàn bộ context, và chưa chạy V80 trên DB local.
- Review: tự review, không có agent `code-reviewer` trong phiên.
