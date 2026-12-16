# Phase 1: DB và vòng đời phiên bản công thức

## Mục tiêu

Bảng phiên bản công thức với duyệt riêng, và `SkillFormulaProvider` cho module khác đọc bản ACTIVE.

## Cần đọc trước

- `pte-api/app/src/main/java/com/pte/scoring/domain/ScoringRubricVersion.java`
- `.../scoring/internal/rubric/service/RubricVersionService.java`, `RubricVersionCommandService.java`, `workflow/RubricActivationWorkflow.java`, `workflow/RubricWorkflowPolicy.java`
- Migration V32 (trigger bất biến), `V79__student_photo.sql`
- Plan `quang-row-level-security`: bảng platform-wide không có `tenant_id` có cần khai báo gì không

## Các bước

1. **Migration `V80__skill_score_formulas.sql`** (backup DB local, được đồng ý rồi mới chạy):
   - Bảng `skill_score_formulas`: cột chuẩn của `BaseEntity`, `version_no` (unique), `status`, `blocks` (JSONB), `expression` (chuỗi chuẩn), `rounding`, tác giả, người duyệt, người cập nhật, `rejection_reason`, các mốc thời gian, `lock_version`.
   - CHECK cho `status`, `rounding`; unique partial index tối đa một dòng ACTIVE; trigger như V32.
   - Seed v1 ACTIVE: `10 + 80 × (Σ(w × avg ÷ 100) ÷ Σ(w))`, HALF_UP.
2. Entity `SkillFormulaVersion` (`reporting/domain`), enum trạng thái và `ScoreRounding`.
3. Repository và `SkillFormulaLifecycleService` (`reporting/internal/formula`): tạo nháp từ ACTIVE, sửa nháp (DRAFT/REJECTED), gửi duyệt, kích hoạt (khóa hàng ACTIVE, `expectedActiveVersionPublicId`), từ chối kèm lý do. Validator phase 0 chạy khi **lưu nháp, gửi duyệt và kích hoạt**. Ghi audit.
4. Chính sách quyền như rubric: tác giả `PLATFORM_ADMIN`/`ACADEMIC_MANAGER`/`ACADEMIC_STAFF`/legacy author; duyệt `PLATFORM_ADMIN`/`ACADEMIC_MANAGER`, không tự duyệt trừ `PLATFORM_ADMIN`.
5. `SkillFormulaProvider` công khai; không có dòng ACTIVE thì ném lỗi, không tự dùng mặc định.

## Test

Chuyển trạng thái hợp lệ và không hợp lệ; ACTIVE/RETIRED không sửa được; tự duyệt bị chặn; kích hoạt chồng `409`; seed v1 đọc ra đúng chuỗi và qua validator; Postgres IT cho trigger và unique ACTIVE nếu có Docker.

## Hoàn thành khi

Provider trả đúng công thức v1 và mọi test vòng đời pass.

## Execution Log

2026-12-12. Đã làm: V80 (bảng, trigger, seed v1), entity `SkillFormulaVersion`, `SkillFormulaProvider` công khai, và package `reporting/internal/formula/version/` (repository, codec, lifecycle service, chính sách quyền, provider, exception).

Khác plan:
- Tách sub-package `version/` vì `internal/formula` đã có 8 class (giới hạn 15).
- Trạng thái là enum lồng `SkillFormulaVersion.Status`.
- Test vòng đời chạy trên Postgres thật (Testcontainers), không dùng mock repository; máy không có Docker thì bị skip.
- `SkillFormulaLifecycleIT` đặt tên `*IT` theo quy ước repo, nên `mvn test` mặc định không chạy; phải chỉ định bằng `-Dtest`.
- Bảng platform-wide: trong `app/src` chưa có row-level security nên không phải khai báo gì thêm.

Chưa có: thao tác xóa bản nháp (rubric có `DISCARD`, plan này không liệt kê).

### Errors Encountered
- Không có lỗi build hay test.

### Root Cause
- N/A

### Resolution
- Sửa sau khi tự review: `activate` kiểm tra quyền duyệt trước khi khóa hàng ACTIVE; thêm test hai lần kích hoạt cùng lúc.

### Test Results After Fix
- `./mvnw -o -q -pl app -am test -Dtest='com.pte.reporting.**.*Test,com.pte.reporting.**.*IT,com.pte.architecture.*Test,ModuleStructureTest'` (JDK 21, xóa `app/target/surefire-reports` trước) → 126 test, 0 fail, 0 error, 0 skip. Trong đó `SkillFormulaLifecycleIT` 5, `SkillFormulaSeedParityTest` 1.
- Chưa chạy toàn bộ test của `pte-api`.
- Chưa chạy V80 trên DB local (chỉ chạy trên container Postgres tạm).
- Review: tự review, không có agent `code-reviewer` trong phiên.
