# Phase 0: Bỏ trọng số tiêu chí

Phụ thuộc: không. Kết quả: điểm câu = `Σ đạt ÷ Σ tối đa × 100`; API và giao diện không còn trọng số tiêu chí.

Không đụng trọng số của dạng bài theo kỹ năng (S/W/R/L ở ma trận đề và công thức kỹ năng).

## Backend (`pte-api/app/src/main/java/com/pte/scoring`)

| File | Việc |
|---|---|
| `rubric/RubricScorer.java` | Cộng `đạt` và `tối đa` bằng số nguyên, làm tròn half-up như cũ. Sửa javadoc |
| `rubric/TraitContribution.java` | Chỉ còn `key, achieved, max` |
| `rubric/RubricParameters.java` | Bỏ `traitWeights` |
| `rubric/EffectiveRubric.java` | Bỏ `weightOf`, `validateWeights` |
| `internal/rubric/service/RubricParametersCodec.java` | `traitWeights` thành khoá tuỳ chọn: đọc được thì bỏ qua, không ghi ra nữa |
| `internal/rubric/service/RubricParametersValidator.java` | Bỏ kiểm tra trọng số |
| `internal/rubric/workflow/RubricDiffService.java` | Bỏ qua các đường dẫn `traitWeights` ở cả hai phía, để so với bản cũ không liệt kê hàng loạt "trọng số bị xoá" |
| `internal/rubric/catalog/RubricCatalogImpl.java` | Bỏ trọng số mặc định |
| `internal/rubric/service/{RubricResponseMapper,RubricReadService,PinnedRubricParametersService}.java` | Không trả `weight`, `defaultWeight`, `traitWeights` |
| `internal/rubric/dto/{TraitDetailsResponse,RubricSimulationResponse}.java`, `dto/response/TaskTypeParametersView.java` | Bỏ trường trọng số; mô phỏng trả `totalAchieved`, `totalMax` (null khi cổng chặn) |
| `internal/constant/RubricConstants.java` | Bỏ hằng và mã lỗi trọng số không còn dùng |
| `dto/response/ExaminerCommandReceiptResponse.java` và các record lồng trong đó | Đọc được biên nhận đã lưu có `effectiveWeight`, `weightedContribution` (bỏ qua trường lạ) |

## Web

vendor-web (`features/scoringrubric`, `features/scoringsimulator`):

- Xoá `_TraitWeightInput.tsx`, `traitWeights.ts` và test của nó.
- `_TraitEditCard.tsx`: bỏ dòng Trọng số. `_TraitWeightEditor.tsx`: bỏ chân thẻ "Khớp chuẩn Pearson / Đặt lại" (chỉ nói về trọng số), đổi tên `_TraitEditor.tsx`.
- `_RubricOverviewTab.tsx`, `_TraitCards.tsx`, `_TraitTable.tsx`: bỏ nhãn `×n` và cột Trọng số.
- `versionEditing.ts`: không gửi `traitWeights`, bỏ kiểm tra trọng số.
- `versionImpact.ts`: câu mẫu "giỏi tiêu chí vừa đổi" dựa theo tiêu chí đổi **mức tối đa** (`traitScales`).
- `versionConstants.ts`, `messages/{vi,en}.ts`: sửa chữ; tab "Tiêu chí, mức và trọng số" → "Tiêu chí và mức".
- `_CalculationSteps.tsx`: còn 4 bước (cộng đạt, cộng tối đa, chia ×100, làm tròn). `_SimulationTrace.tsx`: bỏ cột Trọng số hiệu lực và Đóng góp.

tenant-web: `ExaminerTraitFields.tsx`, `traitText.ts`: bỏ trọng số và đóng góp, sửa câu công thức.

`packages/api-client/src/types/{scoringrubric,scoreexplanation}/index.ts`: bỏ các trường tương ứng.

## Test

- Test chấm "golden" với trọng số mặc định **giữ nguyên số mong đợi**: bằng chứng điểm không đổi.
- Test đặt trọng số khác mặc định: xoá hoặc viết lại theo mức tối đa.
- Test mới: giải mã tham số cũ có `traitWeights`; đọc biên nhận giám khảo cũ; diff giữa bản cũ và bản mới không nhắc trọng số.
- `mvnw test` (dùng `MAVEN_OPTS=-Xmx768m`); web: `tsc`, `eslint`, `vitest` cho vendor-web và tenant-web.

## Hoàn thành khi

- Tìm trong code không còn `traitWeights` / `effectiveWeight` / `weightedContribution`, trừ chỗ đọc dữ liệu cũ và test của nó.
- Toàn bộ test đạt.

## Execution Log

Ngày 2026-12-13. Code xong, chưa commit, chưa kiểm tra trên trình duyệt.

Khác với bảng trên: khối "cách tính" của mô phỏng có 5 bước (điểm từng tiêu chí, cộng đạt, cộng tối đa, chia ×100, làm tròn), không phải 4.

### Errors Encountered

- 3 test backend đỏ ở lần chạy đầu: 2 test so seed V32 từng byte, 1 test chấm lại.
- Web: type check vendor-web lỗi ở `_SimulationTrace.tsx` (còn truyền `rubric`) và ở các test cũ; 1 test còn mong nhãn "trọng số".

### Root Cause

- Seed V32 vẫn chứa `traitWeights` (migration giữ nguyên), còn bộ mã hoá không ghi trường này nữa.
- Test chấm lại dựa trên một thay đổi trọng số, nay không còn.
- Test và một chỗ gọi component viết theo hình dạng cũ.

### Resolution

- So seed sau khi bỏ `traitWeights` (`RubricVersionFixtures.seedWithoutWeights()`).
- Test chấm lại chuyển sang tắt cổng.
- Sửa lời gọi component và các test web theo trường mới (`totalAchieved`, `totalMax`, `traitScales`).

### Test Results After Fix

- pte-api `mvnw test`: 6261 test, 0 lỗi, 106 bỏ qua (IT không chạy). Test thêm sau đó `TraitContributionCompatibilityTest` chạy riêng, đạt.
- vendor-web: `tsc` sạch, `vitest` 1243/1243, `eslint` 0 lỗi (còn cảnh báo ở file không đụng tới).
- tenant-web: `tsc` sạch, `vitest` 1276/1276, `eslint` 0 lỗi.
- Tìm `traitWeights` / `effectiveWeight` / `weightedContribution`: chỉ còn hằng đọc dữ liệu cũ, migration V32 và test.
