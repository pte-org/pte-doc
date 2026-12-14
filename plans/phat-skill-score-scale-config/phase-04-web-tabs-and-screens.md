# Phase 4: Web — hai tab và trình ghép khối

## Mục tiêu

Hai tab trong "Tiêu chí chấm"; tab mới có danh sách, trang xem, trang ghép khối kéo thả và duyệt. **Mockup trình ghép khối phải được người dùng duyệt trước khi code.**

## Cần đọc trước

- `apps/vendor-web/features/questionbank/components/QuestionBankView.tsx` (`Tabs`, `useRememberedState`: tab là state được nhớ)
- `features/scoringrubric/` (danh sách, chi tiết, thanh trạng thái, hộp kích hoạt/từ chối, `versionApi.ts`, messages)
- `packages/api-client/src/{requests,types}/scoringrubric`
- `app/(dashboard)/admin/scoring-rubric/page.tsx`
- `package.json` của vendor-web và `@pte/ui`: đã có thư viện kéo thả nào chưa; nếu chưa, đề xuất và hỏi trước khi thêm
- Phase 2

## Các bước

1. api-client: types và requests cho `skill-score-formulas`.
2. Feature `features/skillformula/`: danh sách (Phiên bản, Trạng thái, Công thức, Thang, Làm tròn, Người cập nhật, Cập nhật gần nhất, Thao tác), trang xem, trang sửa.
3. **Trình ghép khối**:
   - Bảng khối: `+ − × ÷`, `( )`, `Σ( )`, `w`, `avg`, Số.
   - `( )` và `Σ( )` là khối chứa; kéo đổi vị trí, xóa khối.
   - Chặn thả `w`/`avg` ngoài `Σ` (kèm lý do) và `Σ` vào trong `Σ`.
   - Có cách bấm bằng chuột/bàn phím để thêm khối, không chỉ kéo thả.
   - Lỗi từ `preview` tô đỏ đúng khối; hiện chuỗi công thức và thang điểm. **Không có phần "Thử nhanh"** trên trang này (người dùng quyết định); muốn tính thử thì dùng trang simulator.
4. Tab: component bọc dùng `Tabs` + `useRememberedState`; route xem/sửa dưới `admin/scoring-rubric/skill-formula/[publicId]`.
5. Gửi duyệt, kích hoạt (so sánh chuỗi công thức cũ và mới), từ chối; chú thích "Áp dụng cho báo cáo xuất bản sau khi kích hoạt".
6. i18n vi/en.

## Mockup đã duyệt (2026-12-12)

Khối chứa vẽ **trên một dòng** (tự xuống dòng khi dài), mỗi cặp ngoặc một nền màu, di chuột thì sáng cả cặp. Dưới đó là **dòng xem trước dạng phân số, chỉ đọc** (vẽ lại từ cây khối, mỗi `÷` thành một phân số). Hộp kích hoạt cũng hiện dạng phân số của bản cũ và bản mới. Phần này thay cho "hộp lồng nhau".

```
← Thang điểm kỹ năng
Công thức v2   ● Bản nháp          [Lưu nháp]  [Gửi duyệt]

KHỐI CÓ SẴN  (kéo vào công thức, hoặc bấm để thêm)
[ + ] [ − ] [ × ] [ ÷ ]   [ ( ) ] [ Σ( ) ]   [ w ] [ avg ] [ Số… ]

CÔNG THỨC
[10] [+] [80] [×] ⟮ Σ⟮ [w] [×] [avg] [÷] [100] ⟯ [÷] Σ⟮ [w] ⟯ ⟯

XEM TRƯỚC
                  Σ( w × avg / 100 )
    10 + 80 ×  ────────────────────────
                        Σ( w )

Làm tròn        [ Half-up ▾ ]
Thang điểm      10 – 90   (tự tính từ công thức)
```

Trang này **không có dòng nào về Overall** (người dùng quyết định). Quy tắc tính Overall vẫn như `plan.md`.

Thả sai (`w`/`avg` ngoài `Σ`, `Σ` trong `Σ`): khối bật về chỗ cũ kèm lý do. Công thức thiếu vế: khối viền đỏ, "Lưu nháp" và "Gửi duyệt" bị mờ. Danh sách phiên bản giống tab "Tiêu chí từng câu", thêm cột Công thức và Thang.

## Test

Unit test cho thao tác trên cây khối (thêm, di chuyển, xóa, chặn thả sai); test component danh sách và trang sửa; hygiene test cho chuỗi i18n. Người dùng tự kiểm tra giao diện trên trình duyệt.

## Hoàn thành khi

Ghép được công thức v1 từ đầu, đi hết vòng duyệt; test và typecheck pass.

## Execution Log

2026-12-12. Đã làm: client API (`packages/api-client` `skillformula`), feature `apps/vendor-web/features/skillformula`, hai tab trên `/admin/scoring-rubric`, route `skill-formula/[publicId]` (xem) và `/edit` (ghép khối), hộp kích hoạt và từ chối, i18n vi/en. Người dùng chọn kéo thả bằng `@dnd-kit/core` (thêm vào `vendor-web`; `@pte/ui` đã dùng sẵn).

Khác plan / ghi chú:
- Kích hoạt và từ chối nằm ở trang xem; trang sửa chỉ dành cho bản nháp và bản bị từ chối.
- Ngoài kéo thả: bấm khối trong bảng để chèn vào con trỏ; chọn khối rồi chuyển trái/phải hoặc xóa; phím Space để nhấc khối, Delete để xóa.
- Dòng xem trước vẽ phân số cho phép chia ở ngoài cùng; phép chia nằm trong tử hoặc mẫu viết bằng `/`, đúng như mockup.
- Trang Simulator và trang "Về PTE" chưa đổi (phase 5).
- Sau khi người dùng xem giao diện (2026-12-12): bỏ nút quay lại "Thang điểm kỹ năng" (dùng breadcrumb) và dòng "Áp dụng cho báo cáo xuất bản sau khi kích hoạt…" ở trang xem và hộp kích hoạt.

### Errors Encountered
- `pnpm install --offline` cắt khoảng 1.500 dòng khỏi `pnpm-lock.yaml` (các gói nhị phân cho hệ điều hành khác, gồm Linux).

### Root Cause
- Chạy lại resolve ở chế độ offline đã ghi đè lockfile theo dữ liệu có sẵn trên máy (suy đoán, chưa xác minh sâu).

### Resolution
- Trả `pnpm-lock.yaml` về bản trong git, thêm tay 3 dòng cho `@dnd-kit/core`, rồi `pnpm install --frozen-lockfile --offline`: đạt, lockfile chỉ đổi 3 dòng.

### Test Results After Fix
- `apps/vendor-web`: `pnpm typecheck` đạt; `eslint` trên feature, route và test mới không báo lỗi; `pnpm test` 168 file, 1239 test đạt; `pnpm build` đạt, có hai route mới.
- `packages/api-client`: `pnpm typecheck` đạt; `pnpm test` 51 file, 990 test đạt.
- Trước khi build, typecheck báo lỗi trong `.next/types` cũ trỏ tới trang không còn tồn tại; build xong thì hết.
- Chưa kiểm: thao tác trên trình duyệt (kéo thả, lưu, duyệt) — người dùng tự kiểm tra; test chạy môi trường node nên không phủ kéo thả.

## Bổ sung sau phase 4: trường "Tên" và hai cách tạo nháp (2026-12-12)

Người dùng yêu cầu khi xem giao diện và đã duyệt:
- Trường **Tên** cho thang điểm kỹ năng: bắt buộc, tối đa 150 ký tự, cho phép trùng; sửa được khi bản nháp hoặc bị từ chối; không hiện trên báo cáo điểm.
- Thứ tự cột: Tên, Phiên bản, Trạng thái, Công thức, Thang, Làm tròn, Người cập nhật, Cập nhật gần nhất.
- Thay nút "Tạo nháp từ bản đang hiệu lực" bằng **Tạo thang điểm kỹ năng** (builder trống ở `skill-formula/new`, chỉ tạo phiên bản khi lưu lần đầu) và **Tạo bản nháp mới** trên dòng (chép tên, khối, cách làm tròn của dòng đó).

Đã làm: migration `V81__skill_score_formula_name.sql` (không sửa V80 vì đã chạy trên DB local; tên mặc định "Công thức PTE chuẩn" cho v1, "Công thức v{số}" cho bản khác); `POST` nhận `{name, blocks, rounding}` thay vì tự chép bản đang hiệu lực; `PUT` thêm `name`; web có ô Tên, cột Tên, route `new`, hook `useFormulaSave`.

### Errors Encountered
- Test mới kiểm thứ tự cột thất bại: "Trạng thái" xuất hiện trước "Phiên bản" trong HTML.

### Root Cause
- Bộ lọc trạng thái nằm trên thanh công cụ, đứng trước bảng; test đã tìm trên toàn trang.

### Resolution
- Test chỉ đọc thứ tự trong `<thead>`.

### Test Results After Fix
- `pte-api`: test `reporting`, `practice`, cấu hình bảo mật và kiến trúc: 436 test, 0 lỗi (gồm test migration V81 trên Postgres).
- `apps/vendor-web`: `pnpm typecheck` đạt; `eslint` không báo lỗi; `pnpm test` 168 file, 1241 test đạt; `pnpm build` đạt, có route `skill-formula/new`.
- `packages/api-client`: `pnpm typecheck` đạt; `pnpm test` 990 test đạt.
- Chưa kiểm trên trình duyệt: lưu lần đầu ở trang tạo mới rồi chuyển sang trang sửa (không test được bằng môi trường node).

Người dùng xem giao diện và yêu cầu tiêu đề giống ma trận đề: trang xem và trang sửa hiện **tên** kèm nhãn `v{số}` và trạng thái; breadcrumb "{tên} v{số}"; thẻ công thức ở trang xem bỏ dòng Tên (hộp kích hoạt vẫn giữ). `vendor-web`: typecheck, eslint, 1241 test, `pnpm build` đạt.

Người dùng yêu cầu khi dùng trình ghép khối: bỏ hai nút "Chuyển sang trái/phải" (đã kéo thả được) và duyệt chuyển "Xóa khối" thành nút × ở góc khối đang chọn; bên dưới chỉ còn ô "Đổi số" khi chọn khối Số. Phím Delete vẫn xóa được. `vendor-web`: typecheck, eslint, 1242 test, `pnpm build` đạt.

Người dùng duyệt đưa lỗi công thức từ mục "Xem trước" lên dải đỏ ngay dưới khung "Công thức" (gộp cả câu từ chối khi thả sai); khung trống hoàn toàn thì không báo đỏ, chỉ ghi "Kéo khối vào đây để bắt đầu". `vendor-web`: typecheck, eslint, 1244 test, `pnpm build` đạt.

Người dùng quyết định **bỏ hẳn lý do từ chối**, kể cả trong DB: migration `V82__drop_skill_score_formula_rejection_reason.sql` xóa cột `rejection_reason`; API không nhận và không trả lý do; web thay hộp nhập lý do bằng hộp xác nhận và bỏ dải "Bị từ chối". Các chỗ trong plan nói "từ chối kèm lý do" không còn đúng. `pte-api`: toàn bộ 6293 test, 0 lỗi (106 bỏ qua); web: typecheck, eslint, 1244 test `vendor-web`, 990 test `api-client`, `pnpm build` đạt.

### UI review: dialog titles, preview, error text

- Reject and activate dialog titles now carry the formula name (“{name}” v{n}).
- The builder hides "Xem trước" until the formula can be drawn; the saved-version view says "Công thức chưa hoàn chỉnh.".
- Formula errors are field-style red text under the canvas, with a red canvas border; a preview that could not be fetched leaves the border as is. FORMULA_OPERAND_EXPECTED no longer says "vế".

### Test Results After Fix

- vendor-web: `pnpm typecheck` pass; eslint clean on the skillformula feature and tests; `vitest run tests/unit/features/skillformula` 32 passed. Not checked in a browser.

### UI review: scale field

- On the builder, "Thang điểm" is a greyed read-only field beside "Làm tròn" (same label style and height), with "Tự tính từ công thức." under it.
- vendor-web: `pnpm typecheck` pass; eslint clean; `vitest run tests/unit/features/skillformula` 32 passed. Not checked in a browser.
