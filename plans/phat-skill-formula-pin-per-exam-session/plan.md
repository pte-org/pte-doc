# Plan: Ghim công thức điểm kỹ năng theo kỳ thi

Status: 🚧 Đã code, test tự động đạt; chưa chạy V92 trên DB local, chưa kiểm tra trên trình duyệt
Date: 2026-12-19
Mode: Medium
Test: default

## Scope Challenge

- **Đã có chưa?** Chưa cho thi chính thức. `ScoreAggregationService` luôn lấy công thức **ACTIVE lúc tính** (`formulas.applied()` ở 3 chỗ). Báo cáo đã publish thì đứng yên nhờ snapshot, nhưng điểm tạm của host và bài **chưa publish** đổi theo mỗi lần admin kích hoạt công thức mới.
- **Dùng lại được gì?**
  - Khuôn ghim rubric theo kỳ thi (`plans/phat-item-score-formula/phase-05-pin-rubric-per-exam-session.md`): ghim lúc sinh đề, `AttemptScoreContextView` mang ghim sang `reporting`.
  - Nhánh của Hùng (luyện tập) đã thêm `SkillFormulaProvider.activeVersionPublicId()` và `version(id)`; `ActiveSkillFormulaProvider.applied(id)` đọc được mọi phiên bản dù trạng thái gì.
- **Độ phức tạp:** Medium. Một cột mới, đổi chỗ lấy công thức ở 3 hàm, nối qua 3 module (`session`, `attempt`, `reporting`). Không đổi giao diện.

## Đã chốt với người dùng (2026-12-19)

| # | Câu hỏi | Kết quả |
|---|---|---|
| D1 | Ghim ở bước nào? | **Lúc sinh đề**, cùng chỗ và cùng lúc ghim rubric: `ExamPublishService.generate` và `SessionCreationService.create` |
| D2 | Kỳ thi cũ (chưa có ghim) thì sao? | **Dùng công thức ACTIVE như hiện nay.** Không chép dữ liệu. Không có bước dự phòng theo template (template chưa từng ghim công thức kỹ năng) |
| D3 | Sinh đề khi không có công thức ACTIVE? | **Từ chối, 409**, giống rubric |
| D4 | Hiện công thức đã ghim trên màn kỳ thi của host? | **Không.** Không đổi giao diện |

## Kết quả mong muốn

- Mỗi kỳ thi ghim công thức kỹ năng đang ACTIVE **một lần** lúc sinh đề, rồi giữ nguyên.
- Điểm tạm của host, phần giải thích điểm và lúc publish của bài trong kỳ thi đó đều dùng công thức đã ghim.
- Kích hoạt công thức mới không đổi kỳ thi đã ghim; kỳ thi sinh đề sau đó dùng bản mới.
- Báo cáo đã publish giữ snapshot như cũ. Luyện tập (đã ghim theo phiên luyện tập, nhánh của Hùng) và trình mô phỏng của vendor (chọn phiên bản để thử) không đổi.

## Việc làm

### 1. Migration `V92__exam_session_skill_formula_pin.sql`

`dev` đã có V90 (practice pins) và V91 (rounding), nên số tiếp theo là V92. Kiểm tra lại số trống trên `origin/dev` ngay trước khi tạo file.

```sql
ALTER TABLE exam_sessions ADD COLUMN skill_formula_public_id uuid;
```

Cho phép trống, không chép dữ liệu (D2). Tên cột theo `practice_sessions.skill_formula_public_id` của V90. Chạy `scripts/check-migrations.sh origin/dev`.

### 2. Ghim lúc sinh đề (`session`)

- `ExamSession` thêm trường `skillFormulaPublicId`.
- Cổng mới **`com.pte.session.ActiveSkillFormulaPin`** (public API của `session`): `Optional<UUID> activeSkillFormulaPublicId()`. `reporting` cài đặt bằng `ActiveSkillFormulaProvider` (trả rỗng khi không có bản ACTIVE). `reporting` đã phụ thuộc `session` nên không sinh vòng; `session` không import `reporting`.
- `ExamPublishService.generate` và `SessionCreationService.create`: lấy ghim cùng lúc với ghim rubric, **trước** khi sinh đề, để thiếu công thức thì không sinh gì. Không có bản ACTIVE thì ném `ExamSkillFormulaNotActiveException` (409, mã `EXAM_SKILL_FORMULA_NOT_ACTIVE`, câu thông báo thân thiện kiểu `EXAM_RUBRIC_NOT_ACTIVE_FRIENDLY`).
- Cổng đọc: `SessionService.skillFormulaOf(UUID sessionPublicId)`, đặt cạnh `rubricVersionOf` (có thể gộp vào `SessionRubricPinQuery` thành một truy vấn đọc cả hai ghim).

### 3. Mang ghim sang tính điểm (`attempt`)

- `AttemptScoreContextView` thêm `UUID skillFormulaPublicId` (cuối record). Sửa mọi chỗ tạo record này, kể cả test.
- `AttemptSummaryQueryService.scoreContext` điền ghim từ `sessions.skillFormulaOf(...)`.

### 4. Tính điểm bằng công thức đã ghim (`reporting`)

- `ScoreAggregationService`: một hàm riêng chọn công thức, `ghim của kỳ thi → ACTIVE` (D2), thay cho `formulas.applied()` ở:
  - `aggregateFromInputs` (điểm của một bài),
  - `aggregateWithTrace` (điểm tạm của host, phần giải thích điểm),
  - `aggregateBatchFromInputs` (publish): bỏ "một công thức cho cả lượt publish"; thay bằng cache theo ghim (`Map<UUID, AppliedFormula>`), bài không ghim dùng **một** bản ACTIVE đọc một lần cho cả lượt. `bases` cache theo cặp (template, công thức) thay vì chỉ template.
- Ghim trỏ tới phiên bản đã RETIRED vẫn đọc được qua `applied(id)`. Ghim không đọc được (phiên bản bị xoá; chỉ DRAFT/REJECTED mới xoá được nên thực tế không xảy ra) thì **báo lỗi**, không lặng lẽ dùng ACTIVE.
- `ScoreSimulationService` (trình mô phỏng của vendor) giữ nguyên.

### 5. Tài liệu

- `pte-doc/scoring/SCORING_FORMULAS.md`: mục phiên bản dùng để chấm ghi thêm công thức kỹ năng ghim theo kỳ thi lúc sinh đề; kỳ thi cũ dùng bản ACTIVE.
- `scripts/database/01_create_tables.sql` đang ứng với V83, cũ hơn nhiều migration: **ngoài phạm vi**, không sửa ở plan này.

## Test

- Sinh đề ghim đúng bản ACTIVE; kích hoạt bản mới sau đó không đổi ghim (`ExamPublishService`, `SessionCreationService`).
- Không có bản ACTIVE: sinh đề trả 409 `EXAM_SKILL_FORMULA_NOT_ACTIVE`, không tạo đề.
- `ScoreAggregationService`: bài có ghim dùng bản đã ghim dù ACTIVE đã đổi; bài không ghim dùng ACTIVE; lượt publish có bài của hai kỳ thi ghim hai bản khác nhau thì mỗi bài đúng bản của mình.
- Cùng template, hai kỳ thi sinh đề trước và sau khi kích hoạt công thức mới ra hai điểm kỹ năng khác nhau.
- Snapshot báo cáo ghi đúng số phiên bản công thức đã ghim.
- `ModuleStructureTest`, `check-migrations.sh`, toàn bộ test backend chạy với `clean`.

## Nghiệm thu trên trình duyệt (người dùng làm)

Build lại `app` (không đổi giao diện).

1. Host tạo kỳ thi A, sinh đề.
2. Vendor kích hoạt một công thức kỹ năng mới cho ra điểm khác hẳn (ví dụ bỏ `10 +`).
3. Host tạo kỳ thi B cùng template, sinh đề.
4. Thí sinh làm bài ở cả hai kỳ thi. Điểm tạm của A theo công thức cũ, của B theo công thức mới. Publish A: điểm không đổi so với điểm tạm.
5. Kỳ thi đã sinh đề trước khi có tính năng này vẫn theo công thức ACTIVE.

## Rủi ro

- **Kỳ thi sinh đề trước khi kích hoạt nhưng publish sau vẫn dùng công thức cũ.** Đúng ý; không có chỗ nào trên giao diện cho biết kỳ thi ghim bản nào (D4), muốn biết phải tra DB.
- **Kỳ thi cũ vẫn đổi theo ACTIVE** cho tới khi publish (D2). Đúng hành vi hiện nay.
- **Lượt publish trộn nhiều công thức:** trước đây cả lượt dùng một bản; nay mỗi kỳ thi một bản. Phần xếp hạng hoặc so sánh trong cùng kỳ thi không bị ảnh hưởng vì một kỳ thi chỉ có một ghim.
- Kỳ thi sinh đề qua đường khác ngoài `generate` và `SessionCreationService.create` sẽ không có ghim (rơi về ACTIVE). Tìm mọi nơi đặt `setRubricVersionPublicId` để chắc không sót.
- `AttemptScoreContextView` đổi hình dạng: mọi nơi tạo record (code và test) phải sửa cùng lúc.

## Ngoài phạm vi

Ghim theo template; hiện ghim trên giao diện; sửa ghim của kỳ thi đã sinh đề; tính lại báo cáo đã publish; sinh lại `scripts/database` 01/02.

## Execution Log

### 2026-12-19

- Code trên `dev` (chưa commit):
  - `V92__exam_session_skill_formula_pin.sql`: thêm cột `exam_sessions.skill_formula_public_id`.
  - Cổng `com.pte.session.ActiveSkillFormulaPin`, `ActiveSkillFormulaProvider` cài đặt.
  - `ExamScoringPins` (session, draft) đọc cả ghim rubric và ghim công thức **trước** khi sinh đề, gán cả hai vào kỳ thi; `ExamPublishService` và `SessionCreationService` dùng nó thay cho `ActiveRubricVersionPin`. Ở `SessionCreationService`, ghim giờ được lấy trước `generateAndPublish` (trước đây ghim rubric lấy sau).
  - `ExamSkillFormulaNotActiveException` (409 `EXAM_SKILL_FORMULA_NOT_ACTIVE`).
  - Cổng đọc `SessionService.skillFormulaOf` (qua `SessionRubricPinQuery`); `AttemptScoreContextView` thêm `skillFormulaPublicId`.
  - `ScoreAggregationService.formulaOf`: ghim của kỳ thi, rồi ACTIVE. Lượt publish cache công thức theo ghim và `ScoringBasis` theo cặp (template, ghim).
- Test thêm: sinh đề ghim công thức; không có công thức ACTIVE thì 409 và không sinh đề; `SessionCreationService` ghim cả hai; điểm dùng bản đã ghim dù ACTIVE khác; lượt publish trộn kỳ thi có ghim và không ghim; `AttemptSummaryQueryService` mang ghim.
- Toàn bộ test backend: 6430 đạt, 0 lỗi. `check-migrations.sh origin/dev` đạt.
- Chưa làm: chạy V92 trên DB local (người dùng tự build), nghiệm thu trên trình duyệt.
