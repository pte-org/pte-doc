# Phase 4: Vendor-web: cấu hình câu hỏi và chi tiết đơn

Status: Completed

## Requirements

- Màn cấu hình câu hỏi cho admin: danh sách, thêm, sửa, bật/tắt, đổi thứ tự, đánh dấu bắt buộc, chọn kiểu câu hỏi (kèm min/max cho kiểu số), xóa.
- Màn chi tiết đơn hiển thị địa chỉ đầy đủ và danh sách câu hỏi kèm câu trả lời (theo snapshot). Đơn cũ hiển thị "Chưa cung cấp".

## Design Constraints

- Tái dùng `PageHeader`, `DataTable`, `Drawer` hoặc dialog có sẵn, công tắc bật/tắt của `@pte/ui`; không tự dựng kiểu riêng (theo `AGENTS.md`).
- Màn cấu hình đặt trong "Cài đặt nền tảng" (mục "Câu hỏi đăng ký"); ô nhập song ngữ VI và EN.
- Nội dung câu trả lời hiển thị dạng văn bản thuần, không render HTML.
- Chuỗi qua `useAdminCopy` và constants.

## Related files

- `apps/vendor-web/features/commercialization/components/ApplicationInfoSections.tsx`, `AdminApplicationsView.tsx`
- `apps/vendor-web/features/commercialization/` (api, types, constants), `features/i18n/adminCopy.ts`
- `packages/api-client` (kiểu đơn có địa chỉ và `answers`; request quản trị câu hỏi)

## Steps

1. API hooks: CRUD câu hỏi, đổi thứ tự.
2. Màn danh sách và form câu hỏi.
3. Mở rộng phần thông tin đơn: địa chỉ và câu trả lời; trạng thái rỗng.
4. Chuỗi VI/EN và test.

## Quality/Testing State

- Unit test: `applicationQuestionForm.test.ts` (8) và `formatApplicationAddress.test.ts` (3) đạt. Toàn bộ vendor-web: 1057/1058 test đạt; test còn lại `perf.test.ts` (đo thời gian) lỗi khi chạy cùng lúc với Maven và đạt khi chạy riêng.
- Trình duyệt (vendor-web, Cài đặt nền tảng): thẻ "Câu hỏi đăng ký" hiển thị 6 câu từ API; thêm câu hỏi (kiểm tra bắt buộc đủ hai ngôn ngữ), đổi thứ tự lên, xóa kèm hộp xác nhận đều hoạt động; đã xóa câu thử khỏi DB.
- Chi tiết đơn: đơn mới hiện địa chỉ đầy đủ và 6 câu trả lời; đơn cũ hiện "Chưa cung cấp" và không có mục sàng lọc.
- Vòng test cuối: sửa câu hỏi kiểu số (ô min/max hiện đúng giá trị, đổi sang kiểu khác thì ô giới hạn biến mất, Hủy giữ nguyên), công tắc bật/tắt trên hàng, chạm giới hạn 10 câu với thông báo tiếng Việt đều chạy đúng.
