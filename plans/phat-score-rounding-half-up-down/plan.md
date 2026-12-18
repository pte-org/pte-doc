# Plan: Chỉ còn 2 kiểu làm tròn điểm: nửa lên và nửa xuống

Status: 🚧 Đã code, test tự động đạt; chưa chạy V90 trên DB local, chưa kiểm tra trên trình duyệt
Date: 2026-12-18
Mode: Easy
Test: default

## Scope Challenge

- **Đã có chưa?** Chưa. Enum `ScoreRounding` (`pte-api/.../shared/formula/ScoreRounding.java`) có 4 kiểu: `HALF_UP`, `HALF_EVEN`, `FLOOR`, `CEILING`. Hai nơi dùng nó: công thức điểm kỹ năng (cột `skill_score_formulas.rounding`) và công thức điểm câu (khoá `itemRounding` trong JSON tham số của phiên bản rubric).
- **Dùng lại được gì?** Java có sẵn `RoundingMode.HALF_DOWN`. Cả hai đường làm tròn (`Fraction.round` cho điểm câu, `CompiledSkillFormula` cho điểm kỹ năng) đều chỉ gọi `rounding.mode()`, nên không phải viết cách tính mới.
- **Độ phức tạp:** Easy. Đổi một enum, một migration chuyển dữ liệu, sửa nhãn trên web và sửa test.

## Đã chốt với người dùng

1. Chỉ còn **2 kiểu**:

   | Mã | Tiếng Việt | Tiếng Anh | 2,4 | 2,5 | 2,6 |
   |---|---|---|---|---|---|
   | `HALF_UP` (mặc định, giữ nguyên) | Làm tròn nửa lên | Half up | 2 | 3 | 3 |
   | `HALF_DOWN` (mới) | Làm tròn nửa xuống | Half down | 2 | 2 | 3 |

2. Bỏ `HALF_EVEN`, `FLOOR`, `CEILING`. Dữ liệu cũ đang dùng 3 kiểu này **đổi thành `HALF_UP`**.
3. **Số âm theo cách của Java:** `HALF_DOWN` cho −2,5 ra −2, `HALF_UP` cho −2,5 ra −3. **Không** ghi chú điều này trên trang mô tả.
4. Áp dụng cho **cả hai** loại công thức (điểm kỹ năng và điểm câu). Danh sách lựa chọn dùng chung một enum.

## Dữ liệu hiện có (DB local, 2026-12-18)

| Nơi lưu | Đang dùng kiểu bị bỏ |
|---|---|
| `skill_score_formulas.rounding` | 12 dòng: `CEILING` 11 (**1 ACTIVE**, 4 DRAFT, 3 REJECTED, 3 RETIRED), `FLOOR` 1 (DRAFT) |
| `scoring_rubric_versions.parameters` → `taskTypes.*.itemRounding` | 0 dòng (mọi phiên bản dùng mặc định) |
| `exam_results.report_snapshot_json` → `"rounding"` | 0 dòng (1 snapshot, đang là `HALF_UP`) |

Không có bảng hoặc cột nào khác chứa các giá trị này.

## Việc cần làm

### pte-api

1. `shared/formula/ScoreRounding.java`: chỉ còn `HALF_UP`, `HALF_DOWN`.
2. **Migration `V90__score_rounding_half_up_down.sql`** (local DB đang ở V87, repo đã có V88, V89):
   ```sql
   UPDATE skill_score_formulas SET rounding = 'HALF_UP'
    WHERE rounding IN ('HALF_EVEN', 'FLOOR', 'CEILING');
   ALTER TABLE skill_score_formulas DROP CONSTRAINT skill_score_formulas_rounding_check;
   ALTER TABLE skill_score_formulas ADD CONSTRAINT skill_score_formulas_rounding_check
       CHECK (rounding IN ('HALF_UP', 'HALF_DOWN'));

   -- Rubric: bỏ khoá itemRounding có kiểu bị bỏ. Không có khoá nghĩa là HALF_UP,
   -- đúng như codec đang ghi (chỉ ghi khoá khi khác HALF_UP).
   UPDATE scoring_rubric_versions v
      SET parameters = jsonb_set(v.parameters, '{taskTypes}', (
          SELECT jsonb_object_agg(e.k, CASE
                   WHEN e.t ->> 'itemRounding' IN ('HALF_EVEN', 'FLOOR', 'CEILING')
                   THEN e.t - 'itemRounding' ELSE e.t END)
            FROM jsonb_each(v.parameters -> 'taskTypes') AS e(k, t)))
    WHERE EXISTS (SELECT 1 FROM jsonb_each(v.parameters -> 'taskTypes') AS e(k, t)
                   WHERE e.t ->> 'itemRounding' IN ('HALF_EVEN', 'FLOOR', 'CEILING'));

   -- Snapshot báo cáo đã publish (cột text): đổi giá trị của khoá "rounding".
   UPDATE exam_results
      SET report_snapshot_json = regexp_replace(report_snapshot_json,
          '"rounding":"(HALF_EVEN|FLOOR|CEILING)"', '"rounding":"HALF_UP"', 'g')
    WHERE report_snapshot_json ~ '"rounding":"(HALF_EVEN|FLOOR|CEILING)"';
   ```
   Lấy bản backup (`pg_dump`) vào `db-backups/` trước khi chạy.
3. Sửa test đang dùng 3 kiểu bị bỏ, thay bằng `HALF_DOWN` hoặc `HALF_UP`, và thêm ca đúng 0,5:
   `ExactEvaluatorTest`, `RubricScorerFormulaTest`, `CompiledSkillFormulaTest`, `SkillFormulaLifecycleIT`, `SkillFormulaControllerTest`, `ItemFormulaParametersTest`, `PublishedItemScoreServiceTest`, `ItemFormulaLifecycleTest`, `TraitContributionCompatibilityTest`.
4. Không đụng `scoring/internal/vendor/speech/TokenAlignment.java`. Nó dùng `RoundingMode.HALF_EVEN` của Java cho việc khác, không phải enum này.

### pte-web

5. `packages/api-client/src/types/skillformula/index.ts`: `type ScoreRounding = "HALF_UP" | "HALF_DOWN"`.
6. Danh sách lựa chọn còn 2: `vendor-web/features/skillformula/constants.ts` (`ROUNDING_OPTIONS`) và `vendor-web/features/scoringrubric/components/_ItemFormulaTab.tsx` (`ROUNDINGS`).
7. Nhãn en/vi. Bỏ khoá của 3 kiểu cũ, thêm khoá `HALF_DOWN`:

   | File | vi | en |
   |---|---|---|
   | `vendor-web/features/skillformula/messages/{vi,en}.ts` | Làm tròn nửa lên / Làm tròn nửa xuống | Half up / Half down |
   | `vendor-web/features/scoringrubric/versionConstants.ts` | như trên | như trên |
   | `vendor-web/features/scoringrubric/messages/{vi,en}.ts` (`roundingRule*`) | từ 0,5 trở lên thì làm tròn lên / từ trên 0,5 thì làm tròn lên, đúng 0,5 thì làm tròn xuống | 0.5 and above rounds up / above 0.5 rounds up, exactly 0.5 rounds down |
   | `vendor-web/features/scoringsimulator/constants.ts` (`round*`) | Làm tròn nửa lên (…) / Làm tròn nửa xuống (…), cùng câu giải thích như dòng trên | Half up (…) / Half down (…) |
   | `tenant-web/features/aboutPte/constants/aboutPteCopy.{vi,en}.ts` (`roundings`) | làm tròn nửa lên / làm tròn nửa xuống | half-up rounding / half-down rounding |

8. Sửa test web: `vendor-web/tests/unit/features/scoringrubric/itemFormula.test.tsx`, `scoringsimulator/calculationSteps.test.tsx`, `scoringsimulator/skillSimulator.test.tsx`.

### Giao diện

Chỉ đổi nội dung ô chọn "Làm tròn" ở màn công thức kỹ năng và tab công thức điểm câu. Bố cục giữ nguyên:

```
Làm tròn: [ Làm tròn nửa lên  ▾ ]
          │ Làm tròn nửa lên   │   ← mặc định
          │ Làm tròn nửa xuống │
```

### pte-doc

9. `scoring/SCORING_FORMULAS.md` dòng 62: liệt kê 2 kiểu mới.

## Thứ tự

1. pte-api (enum, migration, test). Build và chạy toàn bộ test backend.
2. pte-web (type, lựa chọn, nhãn, test). Chạy lint, typecheck, unit test của `vendor-web` và `tenant-web`.
3. Backup DB, chạy `app` để Flyway áp V90.
4. Người dùng kiểm tra trên trình duyệt.

`app`, `web-vendor`, `web-tenant` phải build lại cùng nhau vì API đổi tập giá trị.

## Tiêu chí nghiệm thu

- **P1** Sau V90, DB không còn giá trị `HALF_EVEN`, `FLOOR`, `CEILING` ở cả 3 nơi lưu. DB từ chối lưu giá trị nào khác `HALF_UP`, `HALF_DOWN`.
- **P1** Màn công thức kỹ năng mở được mọi phiên bản cũ; bản ACTIVE hiện "Làm tròn nửa lên".
- **P1** Chọn "Làm tròn nửa xuống" rồi lưu, gửi duyệt, kích hoạt được, ở cả công thức kỹ năng và công thức điểm câu. Điểm có phần lẻ đúng 0,5 bị làm tròn xuống; trên 0,5 vẫn làm tròn lên.
- **P1** Gọi thẳng API với `FLOOR` hoặc `CEILING` bị từ chối (400), không lỗi 500.
- **P2** Ô chọn, trang mô phỏng và trang Về PTE hiện đúng nhãn en/vi của 2 kiểu.

## Kiểm tra trên trình duyệt (người dùng tự làm)

1. Vendor, "Thang điểm kỹ năng": mở bản ACTIVE, thấy "Làm tròn nửa lên". Ô chọn chỉ có 2 lựa chọn.
2. Tạo bản nháp, chọn "Làm tròn nửa xuống", xem trước với số liệu ra đúng ,5, thấy làm tròn xuống.
3. Vendor, "Tiêu chí từng câu", tab công thức điểm câu: ô chọn chỉ có 2 lựa chọn, lưu nháp giữ đúng lựa chọn.
4. Trang mô phỏng chấm điểm và trang Về PTE (tenant-web) hiện đúng tên kiểu làm tròn.

## Rủi ro

- **Công thức kỹ năng đang ACTIVE đổi từ làm tròn lên thành làm tròn nửa lên.** Điểm kỹ năng tính sau migration có thể thấp hơn 1 điểm ở chỗ phần lẻ dưới 0,5. Báo cáo đã publish giữ số đã lưu, chỉ đổi tên kiểu làm tròn trong snapshot.
- **Sửa lịch sử:** các bản RETIRED và REJECTED cũng bị đổi kiểu làm tròn, nên không còn biết trước đây chúng làm tròn lên. Chấp nhận vì không có production (xem ghi chú "Local data only").
- **DB của thành viên khác** có thể có dữ liệu khác DB local. Migration xử lý theo giá trị, không theo số dòng, nên vẫn đúng.
- Số âm: `HALF_DOWN` cho −2,5 ra −2 (đã chốt mục 3, không ghi chú trên giao diện).

## Ngoài phạm vi

Thêm kiểu làm tròn khác; làm tròn đến số lẻ thập phân; đổi cách tính Overall; đổi các phép làm tròn nội bộ dùng `RoundingMode` của Java (trọng số, chi phí, Azure).

## Session Notes

### 2026-12-18

- Người dùng duyệt plan, đã code bước 1, 2 và tài liệu (mục 9). Chưa commit.
- pte-api: toàn bộ test chạy với `clean` đạt. Lần chạy đầu có 48 lỗi ở 9 lớp `*PostgresTest` do `target/classes` còn sót `V88__create_exam_in_one_step.sql` từ nhánh khác (Flyway báo trùng số 88); `clean` xong chạy lại 93 test Postgres đạt, gồm cả V90 trên Postgres.
- Thêm test: `ExactEvaluatorTest` (2,4 / 2,5 / 2,6 / −2,5 với 2 kiểu), `SkillFormulaControllerTest` (gửi `HALF_EVEN`, `FLOOR`, `CEILING` bị 400).
- pte-web: typecheck, lint (0 lỗi) và test của `vendor-web`, `tenant-web` đạt. `replay/perf.test.ts` của vendor-web có lúc vượt ngưỡng thời gian khi chạy cả bộ, chạy riêng thì đạt; không liên quan việc này.
- Còn lại: bước 3 (backup DB, chạy `app` để áp V88–V90 trên DB local) chờ người dùng đồng ý; bước 4 người dùng kiểm tra trên trình duyệt.

### 2026-12-19

- Người dùng chạy compose: V90 lỗi vì trigger của V80 chặn sửa dòng ACTIVE và RETIRED (`RETIRED row is immutable`). V88, V89 đã áp; V90 rollback, không ghi vào `flyway_schema_history`.
- Sửa V90: tắt trigger update của `skill_score_formulas` và `scoring_rubric_versions` trong lúc đổi dữ liệu rồi bật lại (giống V81). Chạy thử trên DB local trong transaction rồi ROLLBACK: đổi 12 dòng, không lỗi.
- Thêm `SkillFormulaRoundingMigrationIT` (V90 trên DB có bản RETIRED dùng `CEILING`), đạt cùng `SkillFormulaNameMigrationIT`.
- Sau khi nhánh được merge `hung/feat/practice-skill-formula-pin` (có `V90__practice_session_scoring_pins.sql`), migration-guard của PR #181 báo trùng version 90. Đổi file của mình thành **`V91__score_rounding_half_up_down.sql`** (file chưa có trên `dev` nên được đổi số); giữ V90 của nhánh Hùng. Guard chạy local với `origin/dev` đạt; 95 test Postgres và migration đạt. Các chỗ ghi "V90" ở trên nay là V91.
- DB local đã ghi version 90 = score rounding trong `flyway_schema_history`, nên phải xoá dòng đó để Flyway chạy V90 của Hùng rồi V91 (V91 chạy lại không đổi gì thêm).
