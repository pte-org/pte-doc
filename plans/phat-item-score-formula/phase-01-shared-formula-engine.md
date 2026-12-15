# Phase 1: Bộ máy công thức dùng chung

Phụ thuộc: không. Kết quả: `scoring` dùng được bộ máy công thức mà không phụ thuộc `reporting`. Điểm kỹ năng không đổi.

## Việc làm

1. Tạo `com.pte.shared.formula` (module `shared` đang khai `OPEN`), chuyển từ `reporting`:
   - `FormulaBlock`, `FormulaError`, `FormulaExpression`, `FormulaParser`, giới hạn khối (60 khối, lồng 4 cấp, số tối đa 12 chữ số nguyên và 4 thập phân);
   - `ScoreRounding`.
2. Cho parser nhận **bộ từ vựng** thay vì viết cứng `w` / `avg`: tên biến nào hợp lệ, có cho dùng khối `Σ` hay không (công thức điểm kỹ năng: có; điểm câu: không). `Variable` giữ tên biến thay cho cờ `isWeight`.
3. Thêm `ExactEvaluator`: tính bằng phân số (`BigInteger` tử và mẫu), trả "không xác định" khi chia cho 0. Dùng cho điểm câu, để kết quả đúng x,5 không bị lệch.
4. `reporting` giữ `FormulaEvaluator` (DECIMAL64) và `CompiledSkillFormula`, chỉ đổi import và khai báo từ vựng `w`, `avg`.

JSON của công thức kỹ năng đã lưu không chứa tên package, nên không phải đổi dữ liệu.

## Test

- Toàn bộ test `SkillFormula*` chạy nguyên, không sửa số mong đợi.
- `ModuleStructureTest` đạt.
- `ExactEvaluator`: chia cho 0; `1 ÷ 3 × 3 = 1`; giá trị đúng x,5 với cả bốn kiểu làm tròn.
- Parser với từ vựng điểm câu: biến lạ bị từ chối; khối `Σ` bị từ chối.

## Hoàn thành khi

`scoring` không import gì từ `reporting`, và test hiện có đạt.

## Execution Log

Ngày 2026-12-13. Xong, chưa commit.

Ngoài danh sách trên, `shared.formula` có thêm `Fraction` (phân số chính xác kèm làm tròn), `FormulaVocabulary` và `FormulaSyntaxConstants` (giới hạn khối, mã lỗi cú pháp; tách khỏi `FormulaConstants` của `reporting`). `RubricScorer` vẫn dùng phân số riêng của nó; phase 2 chuyển sang `Fraction`.

### Errors Encountered

Không có.

### Root Cause

Không áp dụng.

### Resolution

Không áp dụng.

### Test Results After Fix

- `mvnw test`: 6272 test, 0 lỗi, 106 bỏ qua (IT không chạy, chỉ biên dịch). Test công thức điểm kỹ năng đạt, chỉ đổi import và tên lớp hằng.
- Sau khi chỉnh lại khoảng cách dòng import: chạy lại nhóm test công thức và `ModuleStructureTest`, đạt.
