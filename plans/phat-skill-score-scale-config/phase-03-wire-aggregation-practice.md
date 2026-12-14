# Phase 3: Nối công thức vào tổng hợp, snapshot, giải thích và practice

## Mục tiêu

API không còn công thức viết cứng. Báo cáo đã publish giữ nguyên số và phần giải thích.

## Cần đọc trước

- `.../reporting/internal/service/aggregation/AggregationCore.java`, `AggregationTrace.java`, `SkillTrace.java`, `SkillTermStep.java`
- `ScoreAggregationService.java`, `ReportPublishService.java`, `ReportSnapshot.java`, `ReportSnapshotCodec.java`
- `.../explain/ScoreSimulationService.java`, `.../dto/response/SkillExplanationResponse.java`
- `.../practice/internal/service/mocktest/PracticeScoreEstimator.java`
- Phase 0, phase 1

## Các bước

1. **`AggregationCore`** giữ việc chọn dạng bài và quy tắc loại (không đổi); bỏ `SCALE_FLOOR`, `SCALE_SPAN`; gọi `SkillFormula.evaluate`. Nhận `SkillFormula` qua tham số. **Overall** = trung bình cộng kết quả chưa làm tròn của bốn kỹ năng rồi làm tròn, thay cho phép tính theo `overallWeight`; chỉ có khi cả bốn kỹ năng được kiểm tra và đều có điểm. Áp dụng cho cả `trace` và `simulate`; `OverallTrace` ghi bốn giá trị đầu vào.
2. **Trace**: `SkillTrace` thêm các bước `Σ` và kết quả thô; `AggregationTrace` thêm công thức đã dùng (phiên bản, chuỗi, cây khối, làm tròn). `weightedSum`/`totalWeight`/`ratio` thành tùy chọn, chỉ có ở snapshot cũ.
3. **Snapshot schema 3**; codec đọc 1, 2 và 3. Schema 1-2 hiểu là công thức cũ, hiển thị như cũ.
4. **`ScoreAggregationService`**: publish lấy công thức **một lần** cho cả cohort; xem trước publish lấy bản ACTIVE; báo cáo đã publish đọc snapshot.
5. Không giới hạn khoảng điểm và không chặn publish. Chỉ xử lý kết quả không chứa nổi trong số nguyên: coi như "Chưa đủ dữ liệu". Kiểm tra mọi nơi giả định 0-100 hoặc 10-90 (cột DB, DTO, thống kê overview) không làm hỏng khi thang khác.
6. **Giải thích** (`SkillExplanationResponse`): trả chuỗi công thức, từng `Σ`, kết quả thô và điểm.
7. **`PracticeScoreEstimator`**: xóa `FLOOR`, `SPAN` và phép tính cuối; chọn dạng bài như cũ rồi gọi `SkillFormula.evaluate`. Giữ quy tắc riêng (bỏ qua tính 0, câu lỗi bị loại). Overall của mock test cũng là trung bình bốn kỹ năng; mock test thiếu một kỹ năng sẽ không còn điểm Overall (hiện nay vẫn có).
8. **Simulator** backend truyền công thức ACTIVE.
9. **Thang hiển thị**: `SkillTrace`/`OverallTrace` thêm `scaleMin`, `scaleMax` (nullable) từ `displayRange`, lưu vào snapshot; response báo cáo, giải thích điểm và ước tính mock test trả hai trường này. Snapshot schema 1-2 trả 10 và 90.

## Test

Test điểm hiện có pass, số không đổi với v1; công thức khác cho kết quả tính tay; practice khớp báo cáo thi; publish dưới A, kích hoạt B, đọc lại vẫn ra A; giải mã fixture schema 1 và 2; cohort không bị lẫn hai công thức; grep không còn hằng 10/80 ở `main`.

## Hoàn thành khi

Toàn bộ test `reporting` và `practice` pass.

## Execution Log

2026-12-12. Đã xong: `AggregationCore` chạy công thức ACTIVE, Overall = trung bình bốn kỹ năng, snapshot schema 3 (đọc 1-3), giải thích và simulator trả từng `Σ` và thang, practice và mock test dùng chung công thức. Chuỗi công thức nằm ở `ScoreSimulationResponse.formulaExpression` và trong trace của snapshot, không lặp lại ở từng `SkillExplanationResponse`.

Hình dạng API đổi (dùng cho phase 4, 5):
- Điểm kỹ năng và Overall trong báo cáo thêm `scaleMin`, `scaleMax`; Overall không còn `appliedWeight`.
- Giải thích điểm thêm `sums`, `inputs` (bốn giá trị thô của Overall), `scaleMin`, `scaleMax`; `weightedSum`, `ratio`, `contribution` là `null` với trace mới. Overall không còn `terms`.
- Kết quả simulator thêm `formulaVersionNo`, `formulaExpression`.
- Ước tính mock test thêm `scales` (khóa `overall`, `speaking`, `writing`, `reading`, `listening`).

Tự review, chưa có review độc lập.

### Errors Encountered
- Biên dịch lỗi ở `PracticeScoreEstimator`: gọi các hàm không tồn tại của `PracticeResponse`.

### Root Cause
- Chuyển `toScoredItem` sang lớp khác bằng cách viết lại theo trí nhớ thay vì chép từ mã gốc.

### Resolution
- Khôi phục đúng logic cũ từ `git show HEAD:...` (`getAiScore`/`getObjectiveScore`, `PracticeScoringStatus.FAILED`).

### Test Results After Fix
- `./mvnw -o -q -pl app -am test -Dtest='com.pte.reporting.**.*Test,com.pte.reporting.**.*IT,com.pte.practice.**.*Test,com.pte.identity.internal.config.*Test,com.pte.architecture.*Test,ModuleStructureTest'`: 435 test, 0 failure, 0 error.
- `./mvnw -o -q test`: 6293 test, 0 failure, 0 error, 106 skipped.
- Sau đó chỉ sửa chú thích "10-90" trong `ExamResult` và `PracticeProgressEntry`; `./mvnw -o -q -pl app -am compile` exit 0.
- `grep` mã chính không còn hằng sàn/biên độ 10/80.
- Chưa kiểm: khởi động cả ứng dụng, V80 trên DB local, gọi API thật.

