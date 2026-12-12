# Plan: Công thức điểm kỹ năng do admin ghép khối trên giao diện
Status: 🚧 Code xong phase 0 đến 5 (2026-12-13), chờ người dùng nghiệm thu
Date: 2026-12-12 (bản 2: đổi từ "3 tham số" sang "ghép khối")
Mode: Hard
Test: default

## Scope Challenge

- **Đã có chưa?** Chưa. Công thức đang viết cứng ở **ba nơi**: `AggregationCore` (API), `PracticeScoreEstimator` (API), `tenant-web/features/aboutPte/utils/scoringEngine.ts` (web). Ngoài ra có chữ "10 + 80" trong simulator của vendor-web và phần giới thiệu PTE của tenant-web.
- **Độ phức tạp:** Hard — bộ phân tích biểu thức, đụng điểm thi chính thức, migration, đổi trace/snapshot, giao diện kéo thả.

## Đã chốt (ràng buộc)

1. Admin ghép công thức từ các khối: `+ − × ÷`, `( )`, **Số**, `avg`, `w`, `Σ( )`. `( )` và `Σ( )` là **khối chứa** (kéo khối khác vào trong).
2. **Một công thức dùng chung** cho bốn kỹ năng; chỉ `w` đổi theo kỹ năng. **Overall = trung bình cộng bốn kỹ năng**: lấy trung bình các kết quả chưa làm tròn, rồi làm tròn theo kiểu của công thức. Một trong bốn kỹ năng "Chưa đủ dữ liệu" thì Overall cũng vậy. Cột `overallWeight` không còn dùng để tính điểm (vẫn giữ trong template).
3. `w` và `avg` **chỉ dùng được trong `Σ`**: giao diện chặn lúc kéo thả, backend kiểm tra lại. Không tính ngầm bằng 0.
4. **Không cho `Σ` lồng trong `Σ`.**
5. Duyệt riêng (DRAFT → PENDING → ACTIVE → RETIRED, và REJECTED), bất biến sau ACTIVE.
6. vendor-web, mục "Tiêu chí chấm", hai tab: "Tiêu chí từng câu" | "Thang điểm kỹ năng", không số đếm trên tab.
7. Công thức của báo cáo = bản ACTIVE **lúc publish**, ghi vào snapshot. Báo cáo đã publish không đổi, không tính lại.
8. Chia cho 0 lúc tính → để trống điểm, hiện dòng có sẵn **"Chưa đủ dữ liệu"** (không phải 0 điểm, không báo lỗi hệ thống). Không thêm ràng buộc về mẫu số lúc ghép khối.

9. Khối Số nhận số không âm, có thập phân. Số âm viết `0 − x`, không có dấu trừ đơn.
10. Làm tròn là ô chọn riêng (không phải khối): HALF_UP, HALF_EVEN, FLOOR, CEILING; áp dụng một lần ở kết quả cuối.
11. `Σ` duyệt dạng bài có `w > 0` cho kỹ năng đang tính **và** đã có điểm trung bình.
12. Trang "Về PTE" của tenant-web lấy kết quả tính từ API thay vì tự tính.

13. Kỹ năng không có dạng bài nào được tính → "Chưa đủ dữ liệu", **không chạy công thức** (giữ hành vi `Σw = 0` hiện nay).
14. **Không kiểm tra mẫu khi lưu, không cảnh báo** (công thức đã được duyệt bên ngoài trước khi nhập). Hệ thống chỉ kiểm tra cú pháp và quy tắc khối (mục 3, 4).

15. **Thang điểm hiển thị do hệ thống tự tính từ công thức** (không có ô nhập, không chặn, không cảnh báo): cho mọi dạng bài cùng `avg = x`, quét `x` từ 0 đến 100 (bước 1), lấy kết quả nhỏ nhất và lớn nhất rồi làm tròn theo công thức. Điểm quét bị chia 0 thì bỏ qua; bỏ hết thì không hiện thang.
    - Báo cáo và mock test: tính theo trọng số thật của đề, cho từng kỹ năng và Overall; báo cáo ghi vào snapshot lúc publish. Snapshot cũ hiểu là 10–90.
    - Câu chữ chung (không gắn với đề): dùng công thức ACTIVE với một dạng bài danh nghĩa `w = 100`.
    - Chỗ nói về kỳ thi PTE thật của Pearson giữ nguyên "10–90".

## Kiến trúc (tóm tắt)

```
reporting (root, công khai)
  SkillFormula          cây khối + kiểu làm tròn; evaluate(terms[w, avg]) -> kết quả + vết   <- MỘT nơi duy nhất tính
  SkillFormulaProvider  active() -> SkillFormula
reporting.internal.formula    parser, validator, evaluator, entity, lifecycle, controller, DTO
AggregationCore               chọn dạng bài (quy tắc loại như cũ) rồi gọi SkillFormula.evaluate
PracticeScoreEstimator        gọi SkillFormulaProvider
tenant-web aboutPte           gọi API, không tự tính
snapshot schema 3             công thức đã dùng + từng Σ + kết quả; vẫn đọc được schema 1 và 2
```

Seed v1: `10 + 80 × ( Σ( w × avg ÷ 100 ) ÷ Σ( w ) )`, HALF_UP. Ngoặc ngoài giữ đúng thứ tự phép tính của code hiện nay (chia trước, nhân 80 sau), nên số không đổi.

## Phases

| # | Phase | Mục tiêu ngắn | Phụ thuộc | Trạng thái |
|---|---|---|---|---|
| 0 | [Bộ máy công thức](phase-00-formula-engine.md) | Cây khối, kiểm tra, tính, vết; không đụng DB | - | [x] 2026-12-12 |
| 1 | [DB và vòng đời](phase-01-scale-version-domain.md) | Bảng phiên bản, seed v1, duyệt riêng, provider | 0 | [x] 2026-12-12 |
| 2 | [API admin](phase-02-admin-api.md) | Bản nháp, kiểm tra, xem trước, đổi trạng thái | 1 | [x] 2026-12-12 |
| 3 | [Nối vào tổng hợp, snapshot, giải thích, practice](phase-03-wire-aggregation-practice.md) | Bỏ công thức cứng ở API, snapshot schema 3 | 1 | [x] 2026-12-12 |
| 4 | [Web: hai tab và trình ghép khối](phase-04-web-tabs-and-screens.md) | Kéo thả, xem trước, duyệt | 2 | [x] 2026-12-12 |
| 5 | [Simulator, màn giải thích, trang Về PTE, tài liệu](phase-05-simulator-docs-verification.md) | Bỏ công thức cứng ở web, nghiệm thu | 3, 4 | [x] 2026-12-13 (chưa nghiệm thu) |

## Tiêu chí nghiệm thu

- **P1** Với v1, điểm **kỹ năng** bằng đúng cách tính cũ trên bộ đầu vào ngẫu nhiên. **Overall** đổi sang trung bình bốn kỹ năng: có thể lệch 1 điểm ở ranh giới làm tròn so với cách cũ, test cũ về Overall phải xem lại từng ca.
- **P1** Overall luôn bằng trung bình bốn kỹ năng, kể cả với công thức không tuyến tính; thiếu một kỹ năng thì không có Overall.
- **P1** Admin ghép công thức, gửi duyệt, người khác kích hoạt; báo cáo publish sau dùng công thức mới, báo cáo publish trước giữ nguyên số và phần giải thích.
- **P1** Practice và báo cáo thi cho cùng kết quả với cùng đầu vào dưới một công thức không mặc định.
- **P1** Không lưu được công thức sai cú pháp, có `w`/`avg` ngoài `Σ`, hoặc `Σ` lồng nhau; gọi thẳng API cũng bị từ chối.
- **P2** Ba nơi từng viết cứng công thức không còn tự tính.
- **P2** Đổi sang công thức `200 × r` thì mọi chỗ nói về điểm của nền tảng hiện thang 0–200; công thức v1 hiện 10–90.
- **P3** Kéo thả chặn được thao tác sai ngay tại chỗ.

## Rủi ro

- **Nhập sai công thức không bị phát hiện** (đã chấp nhận, mục 14). Bỏ sót một khối hoặc nhầm phép toán vẫn đúng cú pháp nên lưu và kích hoạt được; báo cáo đã publish bằng công thức sai thì không tính lại. Phòng vệ còn lại: người duyệt trong hệ thống đối chiếu chuỗi công thức với bản đã duyệt bên ngoài, và admin tự chạy thử ở simulator (không bắt buộc).
- **Không giới hạn khoảng điểm** (quyết định của người dùng): không chặn publish, không tự cắt số, để admin đổi sang thang khác (kể cả trên 100). Hệ quả: kết quả lạ (âm, quá lớn) vẫn publish được. Giới hạn kỹ thuật duy nhất: kết quả không chứa nổi trong số nguyên 32-bit thì coi như "Chưa đủ dữ liệu" (dùng `intValueExact`, không để tràn số âm thầm).
- **Thang hiển thị (mục 15) giả định mọi dạng bài đúng cùng một tỉ lệ.** Công thức đo độ chênh giữa các dạng bài có thể cho điểm ngoài thang hiển thị. Câu chữ chung dùng trọng số danh nghĩa nên với công thức phụ thuộc phân bố `w` có thể khác thang của một đề cụ thể.
- **So sánh IELTS/CEFR** trên trang "Về PTE" là của Pearson trên thang 10–90. Nếu nền tảng đổi sang thang khác thì điểm của nền tảng không còn so được với bảng đó; cần báo giảng viên.
- **Phần giải thích điểm phải viết lại** (API, snapshot, web). Trường `weightedSum`/`totalWeight`/`ratio` chỉ có nghĩa với công thức cũ; báo cáo cũ vẫn hiển thị theo kiểu cũ.
- **Đổi công thức đúng lúc publish.** Lấy công thức một lần cho cả cohort. Điểm tạm tính của Host có thể lệch; ghi chú trên giao diện.
- **Ripple test** ở `reporting` và `practice`.
- **Quy tắc kích thước code:** class ≤ 300 dòng, package ≤ 15 class.
- **Migration** V80 (V79 là mới nhất lúc lập plan): backup DB local và hỏi trước khi chạy.

## Ngoài phạm vi

Công thức riêng từng kỹ năng, khối `min`/`max`, tính lại báo cáo đã publish, khóa công thức theo ca thi, chỉnh `w` (đã có ở template).

## Session Notes
<!-- Updated by cook automatically — do not edit manually -->

**Last active:** 2026-12-13
**Phase in progress:** không; phase 5 code xong, ở cổng duyệt
**Status:** Toàn bộ phase đã code và test tự động đạt. Người dùng chưa nghiệm thu trên trình duyệt. Chưa commit.

### Decisions made this session
- Vòng đời nằm ở `reporting/internal/formula/version/`.
- Người dùng duyệt thêm thao tác xóa nháp (`DELETE /{publicId}`).
- Kích hoạt cần `lockVersion` của bản đang duyệt; `active` và `active/evaluate` công khai.
- `SkillFormula` là **interface** công khai ở gốc module `reporting`; bản cài đặt nằm trong `internal/formula`.
- Tên khối tổng trong code là `SUM` (giao diện vẫn hiện `Σ`).
- Giới hạn kỹ thuật cho khối Số: chỉ chữ số, tối đa 12 chữ số nguyên và 4 chữ số thập phân.
- Overall không còn trọng số áp dụng; thang hiển thị lưu trong điểm và snapshot, schema 1-2 đọc ra 10-90.
- Công thức có trường Tên (V81), bắt buộc, cho trùng; `POST` nhận `{name, blocks, rounding}`, không còn tự chép bản đang hiệu lực.
- Từ chối công thức không cần và không lưu lý do (V82, người dùng quyết định 2026-12-12).
- Kéo thả dùng `@dnd-kit/core` (người dùng chọn). Khi thêm thư viện web không để pnpm viết lại lockfile.

### Next immediate action
Người dùng build lại Docker (`app`, `web-tenant`, `web-vendor`, `web-practice`) và nghiệm thu theo bước 5 của phase 5. Sau đó commit nếu được yêu cầu.

## Nhật ký review

Tự phản biện, chưa có review độc lập (phiên này không có agent `plan-reviewer`).
