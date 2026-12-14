# Phase 5: Simulator, màn giải thích, trang Về PTE, tài liệu

## Mục tiêu

Web không còn viết cứng công thức; tài liệu đúng hiện trạng; nghiệm thu toàn luồng.

## Cần đọc trước

- `apps/vendor-web/features/scoringsimulator/` (`_SkillCalculationSteps.tsx`, `_CalculationSteps.tsx`, `_SimulationTrace.tsx`, `constants.ts`)
- `apps/tenant-web/features/aboutPte/` (`utils/scoringEngine.ts`, `constants/aboutPteCopy.{vi,en}.ts`, `components/_SkillMatrix.tsx`)
- Màn giải thích điểm của tenant-web: tìm nơi dùng `packages/api-client/src/types/scoreexplanation`
- `personal-docs/algorithms_and_calculations.md`, `personal-docs/business/api/`

## Các bước

1. Simulator: chọn phiên bản công thức (mặc định ACTIVE); hiện chuỗi công thức và từng `Σ` thay cho các bước cố định. Trang sửa nháp có link sang simulator.
2. Màn giải thích điểm: báo cáo schema 3 hiện theo công thức; schema cũ hiện như cũ.
3. Mọi chỗ mô tả hoặc hiển thị cách tính Overall (simulator, giải thích điểm, "Về PTE") đổi sang "trung bình cộng bốn kỹ năng". Trang "Về PTE": bỏ phép tính trong `scoringEngine.ts`, lấy kết quả từ API; chữ "10 + 80 × tỉ lệ" lấy từ công thức ACTIVE hoặc viết lại không nêu số.
3b. **Bỏ chữ "10–90" viết sẵn** ở phần nói về điểm của nền tảng, lấy `scaleMin`/`scaleMax` từ API (không có thì bỏ con số):
   - `tenant-web`: `features/exams/constants/attemptReviews.ts` (`SCALE_NOTE`) và `packages/ui/src/i18n/LocaleProvider.tsx` (khóa `tenant.attemptScore.scaleNote`, vi và en); bỏ luôn ý "mọi câu 0 điểm vẫn được 10". `aboutPteCopy.{vi,en}.ts` (mô tả trang, bước 4, ghi chú nguồn, chú thích ma trận), `aboutPteLanding.{vi,en}.ts` (bước "Kỹ năng & Overall").
   - `vendor-web`: `features/scoringsimulator/constants.ts` (`stepScale`).
   - `pte-practice`: `common/i18n/{vi,en}.ts` (`estimateHint`, `estimateSkillHint`, `mockTitle`, `mockBody`), `features/progress/EntryScoreBadge.tsx` (`ESTIMATE_MAX = 90`), màu cao/thấp trong `features/mockTests/mock-test-row.ts` tính theo vị trí trong thang, `features/scoringGuide/ScoringGuideDialog.tsx`.
   - **Giữ nguyên** thông tin về kỳ thi Pearson (giới thiệu, bảng so sánh, từ điển thuật ngữ, `scoreConversion` sang IELTS/CEFR/TOEFL).
4. Tài liệu: sửa `algorithms_and_calculations.md` (mục hard-code và điểm lưu ý số 3), thêm API, cập nhật `plan.md`.
5. Nghiệm thu thủ công (người dùng): ghép công thức mới, thử, duyệt bằng tài khoản khác, kích hoạt, publish, xem giải thích; kích hoạt lại v1 dưới dạng phiên bản mới; kiểm tra báo cáo vừa publish không đổi và mock test practice.
6. Chạy toàn bộ test `pte-api` và `pte-web`; báo đúng kết quả, kể cả test bị bỏ qua.

## Hoàn thành khi

Tiêu chí nghiệm thu trong `plan.md` được kiểm; việc tồn đọng được ghi lại.

## Execution Log

2026-12-13. Người dùng duyệt 4 mockup rồi mới code.

Đã làm:
- `pte-api`: `POST /score-simulations` nhận `formulaVersionPublicId`, trả `formulaRounding`; tiến độ practice và danh sách mock test trả `estimatedScale`.
- `packages/api-client`: kiểu và request cho `active`, `active/evaluate`, trường mới của simulator và thang điểm.
- `vendor-web`: tab "Kỹ năng & điểm tổng" chọn phiên bản công thức, hiện công thức và từng `Σ`. Nút "Thử tính điểm" ở trang sửa nháp đã làm rồi bỏ theo ý người dùng (2026-12-13).
- `tenant-web` "Về PTE": bỏ phép tính ở trình duyệt, lấy điểm từ API công khai; Overall là trung bình bốn kỹ năng; quy đổi IELTS/CEFR chỉ khi thang là 10–90.
- `tenant-web` thẻ điểm bài thi: một dòng "Thang điểm: min – max" dưới hàng thẻ (ẩn khi các điểm khác thang), bỏ ghi chú "thang 10–90". Sau khi xem, người dùng bỏ dòng thang dưới từng thẻ (2026-12-13).
- `pte-practice`: lịch sử mock test lấy điểm tối đa từ API, màu cao/thấp tính theo thang, chữ "thang 10-90" đổi thành "thang điểm của nền tảng".
- Tài liệu: `algorithms_and_calculations.md`, `business/api/proctor-reporting-notification.md`.

Khác plan:
- Bước 2 không có việc: web và app không có màn giải thích điểm, chỉ có thẻ điểm.
- `vendor-web` `stepScale` đã được thay bằng các bước theo công thức.
- `pte-app` không có chữ "10–90" viết cứng.
- Bước 5 (nghiệm thu thủ công) chưa làm: phần của người dùng.

### Errors Encountered
- Test `vendor-web` không resolve được import `@/`; test hygiene của simulator bắt từ "any" trong comment.
- `api-client` không có tùy chọn gọi không kèm token.
- `tenant-web` typecheck: TS2352 ở `scoredResult`; TS2307 trong `.next/types` cũ.
- Test `labPresets` sai vì công thức giả trong test khác công thức mẫu.
- `pte-practice`: 22 file test không nạp được (`@mdi/js`, `react-markdown` chưa có trong `node_modules`); 1 test màu điểm mới viết chọn sai số.

### Root Cause
- vitest của web không khai báo alias; test hygiene so chuỗi trên cả comment.
- Client xác định đường dẫn công khai bằng danh sách `PUBLIC_AUTH_PATHS`.
- `.next/types` sinh từ lần build cũ; phần còn lại là lỗi trong code/test vừa viết.
- `node_modules` của `pte-practice` cũ hơn `package.json`.

### Resolution
- Dùng import tương đối, sửa comment, thêm hai đường dẫn vào `PUBLIC_AUTH_PATHS`, sửa ép kiểu, build lại, sửa hai test.
- `npm install --no-save` trong `pte-practice`; lockfile không đổi.

### Test Results After Fix
- `pte-api`: `./mvnw -o -q test` 6271 test, 0 lỗi, 106 bỏ qua (cần `lifecycle.test.db.url` hoặc key AI thật); `-Dtest='SkillFormula*IT'` 10/10 đạt (Testcontainers).
- `packages/api-client`: typecheck đạt, 995 test đạt. `packages/ui`: typecheck đạt, 432 test đạt.
- `tenant-web`: build, typecheck, lint đạt (3 cảnh báo cũ), 1272 test đạt.
- `vendor-web`: build, typecheck, lint đạt (6 cảnh báo cũ), 1248 test đạt.
- `pte-practice`: typecheck, lint, build đạt, 132 file test đạt (sau khi cài package).
- Chưa kiểm: thao tác trên trình duyệt và luồng nghiệm thu.
