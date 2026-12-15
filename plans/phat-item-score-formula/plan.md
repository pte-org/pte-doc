# Plan: Công thức điểm câu do admin ghép khối, theo từng dạng bài

Status: 🚧 Đã code xong phase 0–4; chờ nghiệm thu trên trình duyệt. Phase 5 (ghim rubric theo kỳ thi) đã nghiệm thu
Date: 2026-12-13
Mode: Hard
Test: default

## Scope Challenge

- **Đã có chưa?** Chưa. Điểm câu đang viết cứng ở `scoring/rubric/RubricScorer.java`: `Σ(trọng số × đạt ÷ tối đa) ÷ Σ trọng số × 100`. Admin chỉ chỉnh được số (mức tối đa, trọng số, bật tắt cổng, mô tả mức).
- **Đã có gì dùng lại được?** Bộ máy công thức và khung kéo thả của công thức kỹ năng (`reporting/internal/formula`, `vendor-web/features/skillformula`); vòng đời nháp → duyệt → kích hoạt của phiên bản rubric.
- **Độ phức tạp:** Hard. Đụng điểm chấm chính thức, đổi cấu trúc tham số rubric, chuyển code giữa các module, ba app web.

## Đã chốt với người dùng

1. Mỗi dạng bài chấm theo tiêu chí có **công thức riêng**, lưu trong **phiên bản rubric**. Duyệt và kích hoạt theo luồng rubric sẵn có.
2. **Bỏ hẳn trọng số tiêu chí** (ô nhập, dữ liệu trong API, cách tính). Độ nặng của tiêu chí = mức tối đa.
3. **Mặc định** (không lưu công thức) = `Σ đạt ÷ Σ tối đa × 100`.
4. Khối theo tên tiêu chí: `[đạt]`, `[tối đa]`; thêm `+ − × ÷`, `( )`, số. **Không có khối `Σ`** (2026-12-13).
5. Chọn được **cách làm tròn** theo từng dạng bài: HALF_UP (mặc định), HALF_EVEN, FLOOR, CEILING. Đổi được cả khi dùng công thức mặc định.
6. Khi lưu chỉ chặn: lỗi cấu trúc, chia cho 0, kết quả ngoài 0–100. **Không** cảnh báo "tăng điểm tiêu chí mà điểm câu giảm".
7. Cổng (tiêu chí cổng = 0 → cả câu 0) và bước làm tròn nằm ngoài công thức. Admin vẫn bật tắt cổng như hiện nay.
8. Trang "Về PTE" tính theo công thức của rubric **đang kích hoạt**, qua một API công khai (2026-12-13).
9. Lúc chấm (chỉ xảy ra ở tổ hợp mà bước kiểm tra khi lưu không thử tới): kết quả > 100 → 100, < 0 → 0, chia cho 0 → tính bằng công thức mặc định. Không câu nào bị kẹt không có điểm (2026-12-13).

## Kiến trúc (tóm tắt)

```
shared/formula            khối, parser, biểu thức, kiểu làm tròn   <- dùng chung reporting + scoring
reporting/internal/formula  giữ cách tính DECIMAL64 của điểm kỹ năng (số không đổi)
scoring/rubric
  RubricParameters        + itemFormula (null = mặc định), itemRounding (null = HALF_UP)
                          - traitWeights
  RubricScorer            cổng -> công thức (phân số chính xác) -> làm tròn     <- MỘT nơi duy nhất chấm
scoring/internal/rubric   kiểm tra công thức khi lưu/kích hoạt, API kiểm tra cho trình soạn
vendor-web                trình ghép khối dùng chung + tab "Công thức điểm câu"
```

Mọi đường chấm (Azure, Gemini, giám khảo, mô phỏng, chấm lại) đều đi qua `RubricScorer`, nên không phải sửa từng nơi.

## Phases

| # | Phase | Mục tiêu ngắn | Phụ thuộc | Trạng thái |
|---|---|---|---|---|
| 0 | [Bỏ trọng số tiêu chí](phase-00-remove-trait-weights.md) | Chấm theo tổng đạt ÷ tổng tối đa, gỡ trọng số khỏi API và giao diện | - | [x] |
| 1 | [Bộ máy công thức dùng chung](phase-01-shared-formula-engine.md) | Chuyển sang `shared`, cho khai báo biến, tính phân số chính xác | - | [x] |
| 2 | [Công thức trong rubric (backend)](phase-02-item-formula-backend.md) | Lưu, kiểm tra, chấm, so sánh phiên bản, API | 0, 1 | [x] |
| 3 | [Trình soạn công thức (vendor-web)](phase-03-web-formula-editor.md) | Tab kéo thả, làm tròn, chạy thử | 2 | [x] |
| 4 | [Màn hiển thị, trang Về PTE, nghiệm thu](phase-04-displays-about-pte-verification.md) | Bỏ công thức viết sẵn, tài liệu | 2, 3 | [ ] |
| 5 | [Ghim rubric theo kỳ thi](phase-05-pin-rubric-per-exam-session.md) | Rubric ghim lúc sinh đề của kỳ thi thay vì theo template | 2 | [x] đã nghiệm thu |

Phase 0 chạy độc lập được và có thể commit riêng.

## Tiêu chí nghiệm thu

- **P1** Với rubric mặc định, điểm câu của mọi tổ hợp mức điểm **bằng đúng** điểm trước khi sửa.
- **P1** Admin ghép công thức, gửi duyệt, kích hoạt; bài chấm theo phiên bản đó dùng công thức mới; bài đã chấm và đề đã ghim phiên bản cũ không đổi.
- **P1** Cùng đầu vào cho cùng điểm ở máy chấm, giám khảo và mô phỏng.
- **P1** Không lưu được công thức sai cấu trúc, chia cho 0, hoặc ra ngoài 0–100; gọi thẳng API cũng bị từ chối, kèm một tổ hợp điểm làm ví dụ.
- **P2** Không còn màn nào hiện trọng số tiêu chí hay công thức điểm câu viết sẵn.
- **P2** Đổi cách làm tròn thì điểm và phần giải thích đổi theo.

## Rủi ro

- **Công thức hợp lệ nhưng vô nghĩa** (ví dụ tăng điểm mà điểm câu giảm, hoặc bỏ sót một tiêu chí): hệ thống không phát hiện, người duyệt phải đọc. Đã chốt ở mục 6.
- **Điểm kỹ năng giả định điểm câu nằm trong 0–100.** Kiểm tra khi lưu là lớp chặn chính. Số tổ hợp quá lớn (nhiều tiêu chí mức cao) thì chỉ kiểm tra được các mức biên, nên có lưới đỡ lúc chấm (mục 9). Đổi lại, công thức sai ở các tổ hợp đó không ai thấy.
- **Dữ liệu cũ còn `traitWeights`:** vẫn đọc được và bỏ qua. Phiên bản nào đã đặt trọng số khác mức tối đa sẽ ra điểm khác khi chấm mới. DB local ngày 2026-12-13 không có phiên bản nào như vậy (v1 ACTIVE, v2 DRAFT).
- **Biên nhận giám khảo lưu dạng JSON** có các trường trọng số sắp bỏ: phải đọc lại được (phase 0).
- **Giới hạn 64 KB** của tham số rubric có thể không đủ khi thêm công thức: nâng ở phase 2.
- **API đổi hình dạng:** `app`, `web-vendor`, `web-tenant` phải build và chạy cùng nhau.
- **Quy tắc kích thước code:** class ≤ 300 dòng, package ≤ 15 class.

Không cần migration: tham số rubric lưu dạng JSON, chỉ thêm khoá tuỳ chọn.

## Ngoài phạm vi

Dạng chấm theo đáp án (trắc nghiệm, điền chỗ trống, sắp xếp đoạn); khối `Σ`, `min`/`max` và điều kiện `if`; chấm lại bài đã có điểm; sửa quy tắc cổng.

## Nhật ký review

Tự phản biện, chưa có review độc lập (phiên này không có agent `plan-reviewer`).

## Session Notes

### 2026-12-13

- Xong phase 0 (bỏ trọng số tiêu chí) ở `pte-api` và `pte-web`; kết quả test ghi trong file phase 0. Chưa commit.
- `app`, `web-vendor`, `web-tenant` phải build lại cùng nhau vì API đổi hình dạng.
- Chưa kiểm tra trên trình duyệt (người dùng tự làm).
- Việc tiếp theo: phase 1.
- Xong phase 1 (bộ máy công thức chuyển sang `shared.formula`). Chỉ `pte-api`, hành vi không đổi. Chưa commit.
- Việc tiếp theo: phase 2.
- Xong phase 2 (công thức trong rubric, backend). Chưa commit. `app` và web vẫn chạy như cũ khi chưa có công thức nào.
- **Trước khi phase 3 xong:** trang soạn rubric hiện tại lưu nháp sẽ làm mất `itemFormula`, `itemRounding` (chỉ có thể có nếu gọi API trực tiếp).
- Việc tiếp theo: phase 3, cần mockup giao diện được duyệt trước khi code.
- Xong phase 3 (tab "Công thức điểm câu" ở vendor-web, khung ghép khối dùng chung). `pte-api` thêm `sample` vào API kiểm tra công thức. Chưa commit, chưa thử trên trình duyệt.
- Ghi chú "lưu nháp sẽ làm mất công thức" ở trên hết hiệu lực khi web đã build lại.
- Việc tiếp theo: phase 4, sau khi người dùng duyệt.

### 2026-12-15

- Xong code phase 4 (API công khai cho trang Về PTE, bốn màn hình, tài liệu). Chi tiết trong file phase 4. Chưa commit.
- `app`, `web-vendor`, `web-tenant` phải build lại cùng nhau.
- Việc tiếp theo: người dùng nghiệm thu 8 bước; đạt thì đánh dấu phase 4.

### 2026-12-15 (tiếp)

- Nghiệm thu phát hiện: rubric ghim theo **template**, không theo kỳ thi. Kỳ thi tạo sau khi kích hoạt v3 nhưng dùng template ngày 09/12 (ghim v1) nên điểm câu vẫn theo công thức mặc định (5/42 → 12). Không phải lỗi code; đúng thiết kế FR-02 hiện có. Công thức điểm kỹ năng thì dùng bản đang hiệu lực lúc tính, không ghim.
- Người dùng muốn ghim theo kỳ thi: viết phase 5, chưa code. Đã chốt D1 (ghim lúc sinh đề), D3 (template thôi ghi ghim), D4 (không hiển thị); D2 cách (a): kỳ thi cũ giữ ghim của template, không viết lại dữ liệu. Chờ lệnh code.
- Phase 5 đã code: migration V87 (dev đã có V84–V86, nên merge dev trước khi build), toàn bộ backend 6314 test đạt.
- Phase 5 đã nghiệm thu sau khi merge dev: kỳ thi 6 ghim v3, điểm câu 100; kỳ thi 5 vẫn v1.
- Cho tới khi làm phase 5, bước 6, 7 của phase 4 phải dùng **template tạo sau khi kích hoạt** (hoặc đổi ghim của template trong DB local sau khi người dùng đồng ý).
