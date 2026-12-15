# Phase 3: Trình soạn công thức (vendor-web)

Phụ thuộc: phase 2.

## Màn hình

Tab mới trong màn soạn phiên bản rubric:

```
Phiên bản rubric 2 · Bản nháp                              [Lưu] [Gửi duyệt]
 Tiêu chí và mức │ CÔNG THỨC ĐIỂM CÂU │ Thông tin & lịch sử

 Dạng bài: [Nói · Read Aloud ▾]     ( ) Mặc định  (•) Tuỳ chỉnh     Làm tròn: [Half-up ▾]

 ┌ Khối ──────────────────┐  ┌ Công thức ───────────────────────────────┐
 │ Nội dung  [đạt] [tối đa]│  │ ( [Nội dung: đạt] + [Phát âm: đạt]       │
 │ Phát âm   [đạt] [tối đa]│  │   + [Trôi chảy: đạt] )                   │
 │ Trôi chảy [đạt] [tối đa]│  │ ÷ ( [Nội dung: tối đa] + ... )           │
 │                         │  │ × [100]                                  │
 │ +  −  ×  ÷  ( )  [số]   │  └──────────────────────────────────────────┘
 └─────────────────────────┘   Khoảng điểm: 0 – 100
                               Chạy thử: Nội dung [10] Phát âm [3] Trôi chảy [5] → 90
```

- Chọn **Tuỳ chỉnh**: điền sẵn công thức mặc định viết rõ từng tiêu chí, nên điểm chưa đổi.
- Chọn lại **Mặc định**: hỏi xác nhận trước khi bỏ công thức đã ghép.
- Ô Làm tròn dùng được ở cả hai chế độ.
- Lỗi hiện tại đúng khối; lỗi chia 0 hoặc ngoài khoảng hiện kèm tổ hợp điểm làm ví dụ.
- Còn lỗi thì không Lưu / Gửi duyệt được.
- Bản đã kích hoạt: chỉ đọc.

## Việc làm

1. Tách khung ghép khối ra `features/formulaBuilder`: `_BlockBuilder`, `_BlockPalette`, `_BlockRow`, `_ChangeNumberField`, `_FormulaIssues`, `blockTree`, `blockRules`, `blockLabel`, `formulaLayout`. Đầu vào qua props: danh sách biến (tên + nhãn), có khối `Σ` hay không, hàm kiểm tra, thông báo lỗi. `skillformula` dùng lại, giao diện không đổi.
2. `features/scoringrubric`: tab mới, chọn chế độ, ô làm tròn, khối chạy thử (gọi API mô phỏng hoặc API kiểm tra); bộ chọn dạng bài dùng chung với tab tiêu chí.
3. `versionEditing.ts`: giữ và gửi `itemFormula`, `itemRounding`.
4. `_VersionDiffPanel` / `versionImpact.ts`: hiện "công thức" và "làm tròn" bằng chữ; hộp kích hoạt thêm câu mẫu "điểm lệch nhau giữa các tiêu chí" khi công thức đổi.
5. `packages/api-client`: kiểu và lời gọi API mới.

Thêm thư viện nào thì kiểm tra lockfile không bị pnpm viết lại.

## Test

- Test công thức kỹ năng hiện có đạt sau khi tách khung.
- Đổi chế độ điền sẵn đúng; chặn Lưu khi có lỗi; chỉ đọc khi đã kích hoạt.
- `tsc`, `eslint`, `vitest`.

## Hoàn thành khi

Ghép, lưu, gửi duyệt và kích hoạt được một công thức trên giao diện; màn công thức kỹ năng hoạt động như cũ.

## Execution Log

2026-12-13. Mockup được duyệt trước khi code.

Đã làm:

- Khung ghép khối chuyển sang `features/formulaBuilder` (kèm `formulaLayout`, `_FormulaFraction`, `useDebouncedValue`). Mỗi bên khai báo một "kit" (chữ, biến, có Σ hay không). Màn công thức kỹ năng giữ nguyên giao diện.
- Tab "Công thức điểm câu" trong màn soạn phiên bản rubric; diff và hộp kích hoạt hiện công thức, làm tròn bằng chữ; thêm câu mẫu "điểm lệch nhau giữa các tiêu chí".
- Ngoài kế hoạch gốc, ở `pte-api`: `POST item-formula/check` nhận thêm `sample {traitScores, wordCount}` (không bắt buộc) và trả `sample {itemScore, gate}`, để ô Chạy thử tính bằng đúng bộ chấm cho công thức chưa lưu (API mô phỏng chỉ chấm theo phiên bản đã lưu).

### Errors Encountered

1. Maven báo `Unresolved compilation problem` khi chạy test.
2. Lỗi biên dịch `ScoreTrace.gate()` không tồn tại.
3. `vitest` vendor-web hỏng 161 test ở các màn không liên quan.
4. `eslint` thêm một cảnh báo biến không dùng ở test mới.

### Root Cause

1. `target/` còn class do trình soạn thảo biên dịch dở.
2. Trường tên là `gateTriggeredBy`.
3. Chạy từ đường dẫn ổ đĩa viết thường (`d:/`), React bị nạp hai lần.
4. Hàm giả trong test khai tham số không dùng.

### Resolution

1. Chạy `mvnw clean test`.
2. Sửa tên trường.
3. Chạy lại từ `D:/`.
4. Khai kiểu bằng ép kiểu, bỏ tham số.

### Test Results After Fix

- `pte-api`: 6316 test, 0 lỗi, 106 bỏ qua (IT không chạy).
- vendor-web: `tsc` sạch, `eslint` 0 lỗi (6 cảnh báo cũ), `vitest` 1258/1258.
- tenant-web: `tsc` sạch, `vitest` 1276/1276.
- `api-client`: `tsc` sạch, `vitest` 997/997.
- Chưa thử trên trình duyệt (kéo thả, lưu, gửi duyệt, kích hoạt).

### Chỉnh sau khi xem giao diện (2026-12-14)

Người dùng thấy khung ghép hai cột bị xuống hàng khó đọc; duyệt mockup mới rồi code:

- Khối ở trên, công thức một dòng chiếm hết chiều ngang (cuộn ngang khi dài), bản xem trước dạng phân số ở dưới. Thay bố cục hai cột trong mockup ban đầu.
- Tên trên khối bỏ phần trong ngoặc ("Nội dung (số từ đúng)" → "Nội dung").
- Màn công thức kỹ năng giữ nguyên.
- Kết quả: vendor-web `tsc` sạch, `eslint` 0 lỗi, `vitest` 1261/1261. Chưa thử kéo thả trên trình duyệt.
- Ô Chạy thử (báo lỗi làm lệch dòng): tên nằm trên ô kèm mức tối đa, ô sai chỉ viền đỏ, lỗi ghi dưới cả hàng, điểm câu hiện "—" khi còn ô sai. `Input` của `packages/ui` thêm prop `invalid` (viền đỏ, không có câu lỗi). vendor-web 1262/1262, tenant-web 1276/1276, ui 432/432.
- Câu lỗi công thức rút gọn theo lựa chọn của người dùng: "Công thức có thể ra tới 145.45 điểm, vượt mức 100." (tương tự cho dưới 0 và chia cho 0), bỏ phần ví dụ tổ hợp điểm. vendor-web 1263/1263.
- Bỏ khung báo "Công thức điểm câu đang lỗi ở: ..." đầu trang theo yêu cầu; lỗi chỉ còn hiện dưới khung công thức. vendor-web 1263/1263.
- Ô Chạy thử đổi thành bảng điểm hai cột (tên bên trái, ô nhập thẳng cột, mức tối đa bên phải) để tên dài không làm lệch hàng. vendor-web 1263/1263.
