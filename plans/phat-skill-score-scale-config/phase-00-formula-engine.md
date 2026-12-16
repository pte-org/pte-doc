# Phase 0: Bộ máy công thức (không đụng DB)

## Mục tiêu

Một thư viện thuần trong `reporting`: nhận cây khối, kiểm tra, tính, và trả vết. Đây là **nơi duy nhất** tính điểm kỹ năng.

## Ngữ pháp

```
Expr   := Term (('+' | '-') Term)*
Term   := Factor (('*' | '/') Factor)*
Factor := Number | Group(Expr) | Sigma(Expr) | 'w' | 'avg'
```

- `w`, `avg` chỉ hợp lệ bên trong `Sigma`. `Sigma` không chứa `Sigma`. Khối chứa không được rỗng.
- Số không âm, tối đa 4 chữ số thập phân. Không có dấu trừ đơn.
- Giới hạn: ≤ 60 khối, lồng ≤ 4 cấp.

## Các bước

1. **Mô hình khối** (JSON giao diện gửi lên): `NUMBER{value}`, `OP{+,-,*,/}`, `VAR{w,avg}`, `GROUP{children}`, `SIGMA{children}`. Parser dựng AST (sealed interface), giữ đúng ngoặc admin đặt.
2. **Chuỗi chuẩn** ASCII (`10 + 80 * (SUM(w * avg / 100) / SUM(w))`) để hiển thị, ghi audit và snapshot.
3. **Evaluator**: `BigDecimal`, `MathContext.DECIMAL64`, trái sang phải, đúng thứ tự cây. Đầu vào là danh sách `(taskType, w, avg)` đã lọc. Danh sách rỗng hoặc chia 0 → "Chưa đủ dữ liệu". Làm tròn ở bước cuối.
4. **Vết**: mỗi `Σ` ghi giá trị từng vòng và tổng; kèm kết quả trước và sau làm tròn.
5. **Validator** trả về danh sách lỗi có **vị trí khối** (để giao diện tô đỏ): lỗi cấu trúc, lỗi phạm vi biến, vượt giới hạn.
5b. **Thang hiển thị** (`displayRange`): nhận trọng số của một kỹ năng, gán mọi dạng bài `avg = x` với `x = 0..100`, trả min/max đã làm tròn; bỏ qua điểm chia 0 hoặc không chứa nổi trong số nguyên; không còn điểm nào thì trả rỗng. Overall: quét trên trung bình bốn kỹ năng. Đây chỉ để hiển thị, không dùng để chặn.
6. Không kiểm tra mẫu khi lưu và không cảnh báo (quyết định của người dùng): validator chỉ xét cú pháp, phạm vi biến và giới hạn.
7. Không dùng SpEL, script engine hay thư viện đánh giá biểu thức.

## Test

- Parser: ưu tiên phép toán, ngoặc, kết hợp trái của `−` và `÷`.
- Từng lỗi validator, kể cả `w` ngoài `Σ` và `Σ` lồng `Σ`.
- **Tương đương công thức cũ**: nhiều đầu vào ngẫu nhiên, so v1 với phép tính `10 + 80 × (Σ/Σw)` hiện tại, chênh 0; gồm ca 54.5 → 55.
- Evaluator: chia cho 0 và danh sách rỗng trả "Chưa đủ dữ liệu", không ném lỗi.
- `displayRange`: v1 ra 10–90; `200 × r` ra 0–200; `90 − 80 × r` ra 10–90; `10 + 320 × r × (1 − r)` ra 10–90; công thức luôn chia 0 trả rỗng.

## Hoàn thành khi

Toàn bộ test pass, không phụ thuộc Spring hay DB, mỗi class ≤ 300 dòng.

## Execution Log

### Errors Encountered
- None

### Root Cause
- N/A

### Resolution
- N/A

### Test Results After Fix
- `./mvnw -o -q -pl app -am test -Dtest='com.pte.reporting.**.*Test,com.pte.architecture.*Test,ModuleStructureTest'` (JDK 21) → 131 test, 0 fail, 0 error, 0 skip. Trong đó `FormulaCompilerTest` 9, `CompiledSkillFormulaTest` 9. (Đính chính ở phase 1: tổng 131 cộng cả file report cũ còn trong `app/target/surefire-reports`, nên cao hơn số test thực chạy.)
- Chưa chạy toàn bộ test của `pte-api` (phase này chỉ thêm file mới).
- Review: tự review, không có agent `code-reviewer` trong phiên.
