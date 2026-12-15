# Phase 5: Ghim rubric theo kỳ thi

Phụ thuộc: phase 2 (rubric có công thức). Không phụ thuộc phase 3, 4.

Trạng thái: **✅ đã nghiệm thu (2026-12-15)**. Đề xuất cùng ngày theo yêu cầu "không ghim theo template, ghim theo kỳ thi được tạo"; người dùng chốt D1–D4 rồi nói làm.

## Vấn đề

Rubric (thang tiêu chí, cổng, mô tả mức, công thức điểm câu) đang ghim theo **template đề thi** (`exam_definitions.rubric_version_public_id`), lúc template được tạo. Mọi kỳ thi tạo từ template đó chấm theo rubric ấy, nên kích hoạt rubric mới rồi tạo kỳ thi từ template cũ vẫn chấm theo rubric cũ. Trên DB local: kích hoạt v3 lúc 13:45 UTC ngày 15/12; kỳ thi tạo lúc 13:50 vẫn dùng v1 vì template id 4 (tạo 09/12) ghim v1.

Template nên chỉ là bản mẫu cấu trúc đề (dạng bài, số câu, trọng số kỹ năng). Việc chấm theo quy tắc nào là chuyện của kỳ thi.

## Kết quả mong muốn

- Mỗi kỳ thi (`exam_sessions`) ghim rubric đang hiệu lực **một lần**, rồi giữ nguyên.
- Mọi bài làm trong kỳ thi (AI, giám khảo, điểm câu, báo cáo) dùng rubric đó, bất kể template cũ đến đâu.
- Kích hoạt rubric mới không đổi kỳ thi đã ghim; kỳ thi ghim sau đó dùng bản mới.
- Công thức điểm kỹ năng không đổi: vẫn là bản đang hiệu lực lúc tính, báo cáo đã phát hành giữ snapshot.
- Luyện tập (không có kỳ thi) giữ nguyên: rubric đang hiệu lực lúc chấm.

## Quyết định

| # | Câu hỏi | Kết quả |
|---|---|---|
| D1 | Ghim ở bước nào của quy trình tạo kỳ thi? | **Đã chốt (2026-12-15): lúc sinh đề** (`ExamPublishService.generate`, DRAFT → READY): đề bị đóng băng, chỉ làm một lần. Nháp có thể nằm lâu và còn đổi được template, nên ghim lúc tạo nháp dễ ghim bản đã cũ. Kỳ thi tạo qua `SessionCreationService.create` (sinh và phát hành ngay) ghim ở chính chỗ đó |
| D2 | Kỳ thi cũ (tạo trước phase này, chưa có ghim ở cột mới) xử lý sao? | **Đã chốt: cách (a)**. Không viết lại dữ liệu: cột mới để trống cho kỳ thi cũ, khi chấm thì đọc ghim của kỳ thi, rồi ghim của template, rồi bản đang hiệu lực (đúng hành vi hiện nay). Chỉ cần migration thêm cột. Đã bỏ cách (b) (chép ghim của template vào cột mới) vì phải viết lại dữ liệu |
| D3 | Template có còn ghim rubric không? | **Đã chốt: thôi ghi khi tạo mới**, giữ cột và trường trả về cho dữ liệu cũ, xoá sau nếu muốn. Tạo template không còn đòi phải có rubric đang hiệu lực |
| D4 | Có hiện rubric đã ghim trên màn kỳ thi của host không? | **Đã chốt: không hiển thị.** Phase này không đổi giao diện |

## Việc làm

1. **Migration `V87`** (dự kiến V84; xem Execution Log) (chỉ thêm cột, không chép dữ liệu): thêm `exam_sessions.rubric_version_public_id uuid` nullable, không khoá ngoại ràng buộc mới ngoài kiểu hiện có của `exam_definitions`. Chạy `scripts/check-migrations.sh`; cập nhật `scripts/database` 01/02 nếu bộ SQL nộp bài mô tả bảng này. Dump DB local trước khi chạy.
2. **Ghim lúc sinh đề (D1)**: `ExamSession` thêm trường; `ExamPublishService.generate` và `SessionCreationService.create` đặt giá trị bằng cổng `ActiveRubricVersionPin` đang có (`assessment`, được `scoring` cài đặt). Chưa có bản đang hiệu lực thì từ chối như template hiện nay (`NoActiveRubricVersionException`). Ghi vào nhật ký kiểm toán `EXAM_GENERATED` kèm số phiên bản.
3. **Đọc ghim theo kỳ thi** ở ba nơi đang đọc ghim của template:
   - `RubricResolver.resolveForExamDefinition` → thêm đường theo kỳ thi; `AiScoringWorker` gọi bằng `evaluation.getSessionPublicId()` (bản ghi chấm đã có sẵn session).
   - `ExaminerTraitRubricReader.ReadContext.read`: đọc theo `answer.getSessionPublicId()`.
   - `ScoreAggregationService`: `AttemptScoreContextView` (module `attempt`) thêm ghim của kỳ thi; `ReportScoreAggregation.rubricVersionPublicId` lấy từ đó. Snapshot báo cáo đã phát hành không đổi.
   - Cần một cổng đọc ghim trong API công khai của module `session`; `scoring` đã phụ thuộc `session` nên không thêm phụ thuộc mới. Kiểm tra bằng `ModuleStructureTest`.
4. **Template**: `ExamDefinitionCommandService` và `HostExamTemplateService` thôi gọi `RubricVersionPinning` khi tạo; `RubricVersionPinning` còn dùng cho bản sao giữ ghim nguồn thì bỏ nốt. Rà màn nào đang hiện `rubricVersionPublicId` của template.
5. **Tài liệu**: `SCORING_FORMULAS.md` (mục ghim rubric), sửa chữ "đề" thành "kỳ thi" ở bước 6, 7 của phase 4.

## Test

- Sinh đề ghim đúng bản đang hiệu lực; kích hoạt bản mới sau đó không đổi ghim.
- `RubricResolver`: kỳ thi có ghim thắng ghim template, template thắng bản đang hiệu lực; kỳ thi cũ không ghim vẫn ra điểm như trước.
- Cùng một template, hai kỳ thi sinh trước và sau khi kích hoạt chấm ra hai kết quả khác nhau theo công thức.
- Giám khảo và AI cùng đọc một phiên bản cho một bài (không dính `RUBRIC_MISMATCH`).
- Báo cáo: `rubricVersionPublicId` theo kỳ thi; báo cáo đã phát hành đọc từ snapshot.
- `ModuleStructureTest`, `check-migrations.sh`.

## Rủi ro

- Kỳ thi sinh đề trước khi kích hoạt nhưng thi sau vẫn chấm theo bản cũ. Đúng ý; không có chỗ nào trên giao diện cho biết kỳ thi đang ghim bản nào (D4), nên muốn biết phải tra DB.
- Có hai nơi lưu ghim (kỳ thi, template cũ) cho tới khi xoá cột cũ (D2 cách a giữ ghim của template làm dự phòng cho kỳ thi cũ); thứ tự ưu tiên phải nằm trong một hàm duy nhất.
- Bài đã chấm trước phase này không đổi: bản ghi chấm lưu sẵn phiên bản rubric của nó.
- Kỳ thi sinh đề qua đường khác ngoài `generate` và `SessionCreationService.create` sẽ không có ghim; kiểm tra bằng cách tìm mọi nơi đặt `examVersionPublicId`.

## Nghiệm thu trên trình duyệt (người dùng làm)

Build lại `app` (phase này không đổi giao diện). Kỳ thi đã sinh đề trước phase này (như session 5) vẫn chấm theo ghim của template; phải tạo kỳ thi mới để thấy ghim theo kỳ thi.

1. Kích hoạt một phiên bản rubric mới (ví dụ công thức Read Aloud chỉ tính Phát âm).
2. Host tạo kỳ thi từ **template cũ** (như id 4), sinh đề **sau** khi kích hoạt, làm bài, giám khảo chấm Phát âm 5/5: điểm câu ra 100.
3. Kỳ thi đã sinh đề **trước** khi kích hoạt vẫn chấm theo bản cũ.
4. Template không đổi gì.

## Hoàn thành khi

Bốn bước trên đạt và toàn bộ test tự động đạt.

## Execution Log

### Đã làm (2026-12-15)

- Migration `V87__exam_session_rubric_pin.sql`: thêm cột `exam_sessions.rubric_version_public_id uuid` nullable, không chép dữ liệu (D2 cách a).
- Ghim lúc sinh đề (D1): `ExamPublishService.generate` và `SessionCreationService.create` ghi bản đang hiệu lực qua cổng `ActiveRubricVersionPin`. Chưa có bản đang hiệu lực thì trả `409 EXAM_RUBRIC_NOT_ACTIVE` và không sinh gì.
- Thứ tự ưu tiên nằm trong một hàm `RubricResolver.examPin(session, template)`: ghim kỳ thi, rồi ghim template, rồi `null` (bản đang hiệu lực). Cổng đọc mới `SessionService.rubricVersionOf`.
- Ba nơi đọc: `AiScoringWorker` gọi `resolveForExam`; `ExaminerTraitRubricReader` dùng `examPin` (đọc một lần cho mỗi cặp kỳ thi/template); `ScoreAggregationService` lấy ghim từ `AttemptScoreContextView.rubricVersionPublicId`, kỳ thi cũ thì lấy ghim template.
- Template (D3): bỏ `RubricVersionPinning`, `NoActiveRubricVersionException` và mã `NO_ACTIVE_RUBRIC_VERSION`; tạo template, nhân bản, host sao chép không còn ghi ghim và không còn đòi có bản đang hiệu lực.
- Tài liệu: mục "Phiên bản rubric dùng để chấm" trong `SCORING_FORMULAS.md` 1.2; bước 6, 7 của phase 4 đổi thành sinh đề trước/sau khi kích hoạt.

### Errors Encountered

- `check-migrations.sh dev` báo trùng số: `dev` đã có V84–V86, nhánh này chưa có.
- Lỗi biên dịch test sau khi đổi constructor và đổi tên `resolveForExamDefinition`.

### Root Cause

- Nhánh `phat/fix/defense-review` chưa merge các migration mới của `dev`.
- Constructor của `RubricResolver`, `ExamPublishService`, `SessionCreationService`, `ExaminerTraitRubricReader` và các service template đổi tham số.

### Resolution

- Đổi tên migration thành V87; `check-migrations.sh` đạt với cả `dev` và `origin/main`. Lưu ý: nếu chạy V87 trên DB local trước rồi mới merge `dev`, Flyway sẽ từ chối V84–V86 chạy sau (out of order). Nên merge `dev` trước khi build.
- Sửa các test theo constructor mới; xoá `ExamDefinitionRubricPinTest` và `HostExamTemplateRubricPinTest` (hành vi ghim template đã bỏ), thay bằng assert ghim `null`.

### Test Results After Fix

- Toàn bộ backend: 6314 test, 0 fail, 0 lỗi, 106 bỏ qua; `ModuleStructureTest` đạt.
- Test mới: kỳ thi có ghim thắng ghim template; hai kỳ thi của cùng template sinh trước/sau khi kích hoạt dùng hai bản khác nhau; giám khảo đọc ghim kỳ thi và kỳ thi cũ rơi về ghim template; báo cáo ghi ghim kỳ thi; sinh đề không có bản đang hiệu lực thì không làm gì.
- pte-web không cần sửa (không màn nào đọc ghim template hay mã lỗi đã bỏ).

### Sai khác so với plan

- Migration là V87 thay vì V84.
- Mã lỗi mới `EXAM_RUBRIC_NOT_ACTIVE` nằm ở module `session`; mã cũ của template đã xoá.
- Nhật ký kiểm toán `EXAM_GENERATED` không ghi thêm số phiên bản rubric (chỉ có UUID trên kỳ thi).
- Bộ SQL `scripts/database` 01/02 không có trong repo nên không cập nhật.
- Dump trước migration: `D:\FPT\9thSemester\pte\db-backups\pte_before_V84_20261215_2136.dump`.

### Nghiệm thu (2026-12-15)

Sau khi merge `dev` (V84–V86 chạy trước V87). Người dùng test trên trình duyệt, đối chiếu DB local:

- Kỳ thi 6 (template id 4, sinh đề sau khi kích hoạt v3): ghim v3. Giám khảo chấm Phát âm 5/5, Nội dung 0, Độ trôi chảy 0: điểm câu 100; AI cũng chấm theo v3.
- Kỳ thi 5 (trước phase 5, cột trống): vẫn chấm theo v1 qua ghim template (12 điểm).
- Template id 4 vẫn ghim v1, không đổi.
- Merge `dev` kéo theo hai sửa test: `ThresholdChangesItemScoreTest` bỏ `traitWeights()` (phase 2 đã bỏ trọng số); `ApiInventoryExportTest` thêm 4 API sinh đề từng bước của `dev`. Toàn bộ backend: 6415 test, 0 fail sau khi sửa.
