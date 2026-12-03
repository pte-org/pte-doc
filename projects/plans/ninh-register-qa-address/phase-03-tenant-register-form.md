# Phase 3: Form đăng ký (tenant-web)

Status: Completed

## Requirements

- Form thêm: Tỉnh/Thành (select), Phường/Xã (select, theo tỉnh), Địa chỉ chi tiết (text) và các câu hỏi sàng lọc lấy từ API.
- Câu bắt buộc có đánh dấu và báo lỗi; câu không bắt buộc bỏ trống được.
- Ô nhập theo kiểu câu hỏi: `TEXT` một dòng, `LONG_TEXT` nhiều dòng, `NUMBER`/`YEAR` ô số (bàn phím số trên mobile), `URL` ô liên kết; báo lỗi định dạng tại chỗ khi rời ô.
- Lỗi từ server (địa chỉ không hợp lệ, thiếu câu bắt buộc) hiển thị đúng ô.
- Đủ chữ VI/EN theo `useRegistrationCopy`; nội dung câu hỏi lấy theo ngôn ngữ đang chọn (`prompt_vi` hoặc `prompt_en`).
- Nếu chưa có câu hỏi nào đang bật thì không hiện phần câu hỏi.

## Design Constraints

- Tuân thủ `AGENTS.md` và `CODING_STANDARDS_WEB`: tái dùng `@pte/ui` (`Select`, `Input`, `Alert`), chuỗi trong constants/i18n, API qua TanStack Query, file dưới 300 dòng, component dưới 150 dòng.
- `RegisterOrganizationView.tsx` đã dài (khoảng 225 dòng): tách phần địa chỉ và phần câu hỏi thành component riêng.
- Tái dùng `OrganizationLocationFields` nếu cho truyền nguồn dữ liệu; nếu không, trích phần chung để hồ sơ và đăng ký dùng chung, không sao chép.
- Hàm gọi API thêm vào `@pte/api-client` (`requests/location`, `requests/application`).

## Related files

- `apps/tenant-web/features/auth/components/RegisterOrganizationView.tsx`, `constants.ts`, `registrationVietnamese.ts`, `hooks/useRegistrationCopy.ts`
- `apps/tenant-web/features/commercialization/api.ts`, `features/profile/components/OrganizationLocationFields.tsx`
- `packages/api-client/src/requests/location/`, `requests/application`, `types/`

## Steps

1. API client: lấy danh mục địa lý công khai; lấy câu hỏi; mở rộng kiểu `SubmitApplicationRequest`.
2. Component địa chỉ (3 ô) và component danh sách câu hỏi động.
3. Mở rộng validate: địa chỉ bắt buộc; câu bắt buộc.
4. Ánh xạ mã lỗi server sang ô tương ứng.
5. Chuỗi VI/EN và test trong `tests/unit/`.

## Quality/Testing State

- Unit test: `registrationAnswers.test.ts` và `registrationForm.test.ts` (kiểm tra từng kiểu câu hỏi, ánh xạ lỗi server). Toàn bộ tenant-web: 148 file, 1223 test đạt.
- Trình duyệt (tenant-web, /register): ba nhóm hiển thị đủ; bấm gửi khi trống báo lỗi đúng từng ô, câu không bắt buộc không báo lỗi; chọn tỉnh mở ô phường; nhập năm 1800 rồi rời ô báo "Nhập năm từ 1900 đến năm nay"; mobile 375px không tràn ngang.
- Vòng test cuối: nộp đơn thành công qua form thật (địa chỉ, 6 câu trả lời lưu đúng, màn xác nhận hiện) và bản tiếng Anh hiển thị đúng; đã dọn dữ liệu thử.
- `tsc` và `eslint` sạch cho `features/auth` và `tests/unit/features/auth`.
