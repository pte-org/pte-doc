# Phase 2: Công thức điểm câu trong rubric (backend)

Phụ thuộc: phase 0, 1.

## Dữ liệu

`RubricParameters` thêm hai trường, theo từng dạng bài:

| Khoá JSON | Kiểu | Không có thì |
|---|---|---|
| `itemFormula` | danh sách khối | công thức mặc định |
| `itemRounding` | `HALF_UP` / `HALF_EVEN` / `FLOOR` / `CEILING` | `HALF_UP` |

Chỉ ghi ra khi khác mặc định, nên phiên bản chưa đụng tới giữ nguyên nội dung.

Biến: `score:<TRAIT>`, `max:<TRAIT>`; `<TRAIT>` phải thuộc dạng bài đó. Công thức điểm câu không có khối `Σ`.

## Chấm (`RubricScorer`)

1. Kiểm tra điểm từng tiêu chí (như cũ).
2. Cổng đang bật và đạt 0 → điểm câu 0, dừng.
3. Tính công thức của dạng bài bằng `ExactEvaluator`; không có công thức thì dùng cách mặc định của phase 0.
4. Lưới đỡ: chia cho 0 → tính lại bằng công thức mặc định; ngoài 0–100 → kẹp về 0 hoặc 100. `rawPercent` giữ giá trị trước khi kẹp. Chấm không bao giờ lỗi vì công thức.
5. Làm tròn theo `itemRounding`.

`ScoreTrace` thêm `formula` (danh sách khối **thực sự đã dùng**: null nếu là mặc định, kể cả khi rơi về mặc định vì chia cho 0) và `rounding`, để màn hình hiện đúng phép tính.

## Kiểm tra khi lưu và kích hoạt (`ItemFormulaCheck`)

Được gọi từ `RubricParametersValidator` (chỉ chạy lúc tạo, lưu, kích hoạt; không chạy lúc chấm).

1. Cú pháp và khối (parser).
2. Dạng chấm theo đáp án mà có công thức → từ chối.
3. Thử các tổ hợp điểm, bỏ qua tổ hợp đã bị cổng chặn:
   - tiêu chí thường: mọi mức 0..tối đa theo phiên bản đang lưu;
   - tiêu chí theo số từ: N từ 1 đến 150;
   - quá 1.000.000 tổ hợp: chỉ thử 0, 1, giữa, tối đa của từng tiêu chí.
4. Lỗi trả về gồm mã, dạng bài và **một tổ hợp làm ví dụ**: `ITEM_FORMULA_DIVIDE_BY_ZERO`, `ITEM_FORMULA_OUT_OF_RANGE`.

Đổi mức tối đa cũng phải kiểm tra lại công thức, vì cùng một công thức có thể ra ngoài khoảng.

## API

- `POST /api/v1/scoring-rubrics/item-formula/check` (đường dẫn gốc lấy theo `RUBRIC_API_PATH`), quyền như mô phỏng. Vào: dạng bài, khối, làm tròn, tham số dạng bài đang soạn. Ra: danh sách lỗi theo vị trí khối, khoảng điểm nhỏ nhất và lớn nhất, chuỗi công thức. Giới hạn kích thước body.
- Mô phỏng (`/simulations`): tự dùng công thức của phiên bản; trả thêm công thức và kiểu làm tròn.
- Đọc rubric và đọc phiên bản: trả `itemFormula`, `itemRounding`.

## Việc khác

- `RubricParametersCodec`: thêm hai khoá tuỳ chọn; nâng `MAX_PARAMETERS_JSON_BYTES` 64 KB → 128 KB và kiểm tra giới hạn body của request lưu phiên bản.
- `RubricDiffService`: coi `itemFormula` của một dạng bài là **một** giá trị (chuỗi công thức), không tách từng khối.
- `ExaminerTraitScoreResolver`, `RubricRescoreService`: không sửa logic, thêm test với công thức tuỳ chỉnh.

## Test

- Công thức mặc định cho đúng điểm của phase 0 trên mọi tổ hợp của mọi dạng bài.
- Công thức viết rõ từng tiêu chí cho cùng kết quả với công thức mặc định.
- Ví dụ Read Aloud N=10, Phát âm ×2: (10, 3, 5) → 84.
- Cổng thắng công thức; bốn kiểu làm tròn.
- Lưới đỡ lúc chấm (Read Aloud đoạn dài hơn 150 từ): ra 112,5 → 100; ra âm → 0; chia cho 0 → điểm theo công thức mặc định.
- Lưu bị từ chối: biến của tiêu chí không tồn tại, chia cho 0, ra ngoài khoảng, công thức ở dạng chấm đáp án.
- Máy chấm, giám khảo, mô phỏng cho cùng điểm (`ScorerSimulatorParityTest` mở rộng).
- Test phân quyền cho API mới.

## Hoàn thành khi

Tạo nháp có công thức qua API, kích hoạt, mô phỏng và chấm thử ra cùng một số.

## Execution Log

Ngày 2026-12-13. Xong phần backend, chưa commit.

Khác với mô tả trên:

- API kiểm tra nhận `taskType`, `blocks`, `taskParameters`; **không** nhận `rounding`, và trả khoảng giá trị **trước** khi làm tròn.
- Mô phỏng không thêm trường riêng: công thức và kiểu làm tròn nằm trong `scoreTrace`.
- Code kiểm tra và đọc ghi khối nằm ở package mới `scoring/internal/rubric/formula` (package `service` đã đủ 15 lớp).
- Lỗi khi lưu trả `data` = `{taskType, errors, violations}`; mỗi loại vi phạm có một tổ hợp ví dụ.

### Errors Encountered

- 2 test đỏ ở lần chạy đầu: tham số quá lớn (70 000 ký tự) và hằng `MAX_PARAMETERS_JSON_BYTES`.

### Root Cause

Plan nâng giới hạn tham số từ 64 KB lên 128 KB, hai test còn ghi số cũ.

### Resolution

Cập nhật hai số trong test.

### Test Results After Fix

- `mvnw test`: 6314 test, 0 lỗi, 106 bỏ qua (IT không chạy).
- Kiểm tra công thức Read Aloud (mọi đoạn 1 đến 150 từ) chạy dưới 1 giây.
- Chưa thử qua HTTP trên máy chạy thật.
