# Plan: Thêm địa chỉ và câu hỏi sàng lọc (QA) vào đơn đăng ký tổ chức

Status: Implemented (not committed)
Date: 2026-12-02
Mode: Hard
Test: default
Owner/slug: Ninh — `ninh-register-qa-address`
Scope: `pte-api` (`billing`, `tenancy`), `pte-web` (`tenant-web`, `vendor-web`, `api-client`), `pte-doc`

## Mục tiêu

Theo yêu cầu của thầy, đơn đăng ký tổ chức (Host register) chỉ cần: mã số thuế, địa chỉ và vài câu hỏi sàng lọc kiểu
"xin vào group Facebook" (thành lập năm nào, đang làm gì...). Sau đó bộ phận kiểm định riêng duyệt và báo qua mail như hiện tại.

Đã chốt với người giao việc:

1. **QA phương án B:** admin cấu hình câu hỏi; mỗi đơn lưu bản chụp (snapshot) nội dung câu hỏi lúc nộp; mỗi câu có cờ bắt buộc/không.
2. **Địa chỉ tách cấp** như hồ sơ tổ chức: Tỉnh/Thành, Phường/Xã (2 cấp), địa chỉ chi tiết.
3. **Mã số thuế giữ nguyên** (không tra cứu VietQR trong task này).
4. **Đơn cũ** hiển thị "chưa cung cấp".
5. **Email và SLA kiểm định giữ nguyên.**

## Scope challenge

### Đã có gì?

- Đơn đăng ký được lưu thẳng trong `Organization` (PENDING); `Organization` **đã có** `address`, `province_code/name`, `ward_code/name`
  (dùng cho hồ sơ tổ chức). Không cần cột địa chỉ mới.
- `VietnamLocationService` (danh mục tỉnh/phường có cache) và `resolve(provinceCode, wardCode)` kiểm tra cặp cha-con.
- Tenant-web có `OrganizationLocationFields` (2 `Select` + hook `useVietnamProvinces/Wards`) nhưng gọi API `/api/v1/locations/vietnam/**`
  chỉ cho `HOST_ADMIN`, nên người đăng ký chưa đăng nhập **không gọi được**.
- Gửi đơn công khai `POST /api/v1/applications` có rate-limit; `PUBLIC_PATHS` khớp đường dẫn chính xác.
- Màn chi tiết đơn ở vendor-web (`ApplicationInfoSections.tsx`), quyền `APPLICATION_READ/REVIEW`.
- `platform_settings` chỉ chứa chuỗi ≤255 ký tự, không hợp để lưu danh sách câu hỏi, nên dùng bảng riêng.

### Tối thiểu là gì?

- Một bảng mới `application_questions` (cấu hình, song ngữ VI/EN, có kiểu câu hỏi để kiểm tra định dạng) và một cột JSONB `application_answers` trên `organizations` (câu trả lời kèm bản chụp câu hỏi VI/EN và cờ bắt buộc).
- Hai endpoint công khai chỉ đọc (danh sách câu hỏi đang bật, danh mục tỉnh/phường) và mở rộng `POST /applications`.
- CRUD câu hỏi cho admin nền tảng.
- Form đăng ký thêm địa chỉ + câu hỏi; màn chi tiết đơn hiển thị địa chỉ + câu trả lời.

### Không làm (YAGNI)

- Câu hỏi chọn một/nhiều đáp án và tải tệp lên (v1 có 5 kiểu: văn bản ngắn, văn bản dài, số, năm, đường dẫn).
- Tra cứu mã số thuế tự động.
- Chấm điểm hay tự động duyệt theo câu trả lời.
- Đa ngôn ngữ cho nội dung câu hỏi (v1 một nội dung; xem câu hỏi mở).

### Độ phức tạp

Hard: đụng DB, API công khai, hai app web. Chia 5 phase, mỗi phase kiểm chứng độc lập.

## Rủi ro đã biết

- **Endpoint công khai:** danh mục địa lý và câu hỏi phải chỉ đọc, giới hạn tần suất; không trả dữ liệu nội bộ.
- **Dữ liệu tự do từ người lạ:** giới hạn độ dài, cắt khoảng trắng, hiển thị như văn bản thuần (không HTML) ở màn admin.
- **Migration:** bảng mới, cột cũ cho phép NULL; đơn cũ không có câu trả lời nên không được làm gãy màn chi tiết.
- **Nhà cung cấp địa lý lỗi:** danh mục bên thứ ba có thể không tải được; form phải báo lý do thân thiện.
- **Đổi câu hỏi giữa lúc người dùng điền:** server là nguồn đúng; nộp thiếu câu bắt buộc mới thì trả lỗi rõ và form tải lại danh sách.

## Câu hỏi mở

Đã chốt: câu hỏi song ngữ VI/EN; địa chỉ bắt buộc với mọi đơn mới; màn cấu hình đặt trong "Cài đặt nền tảng"; câu trả lời lưu JSONB.
Còn mở: thầy chưa chốt bộ câu hỏi, nên migration seed 6 câu gợi ý (xem phase 1) để admin sửa lại.

## Định hướng UI

- **Form đăng ký:** 3 nhóm: Thông tin tổ chức; Địa chỉ (Tỉnh/Thành và Phường/Xã cùng hàng, Địa chỉ chi tiết ở hàng dưới); Về tổ chức của bạn (câu hỏi sàng lọc, một cột, ô nhập đúng kiểu, dấu `*` cho câu bắt buộc, lỗi dưới ô). Không có câu hỏi đang bật thì ẩn nhóm 3.
- **Cài đặt nền tảng (vendor-web):** thẻ "Câu hỏi đăng ký", mỗi hàng gồm nội dung VI/EN, kiểu, nhãn bắt buộc, công tắc bật/tắt, sửa, xóa; thêm/sửa trong Drawer; đổi thứ tự bằng nút lên/xuống.
- **Chi tiết đơn (vendor-web):** mục Địa chỉ (một dòng, có nút sao chép) và mục Thông tin sàng lọc (câu hỏi: trả lời theo bản chụp); link mở tab mới với `rel="noopener noreferrer"`; đơn cũ hiện "Chưa cung cấp".

## Phases

| # | Phase | Trạng thái |
|---|---|---|
| 1 | [Dữ liệu và quản trị câu hỏi (API)](phase-01-questions-data-admin-api.md) | Completed |
| 2 | [Gửi đơn: địa chỉ, câu trả lời, endpoint công khai](phase-02-submit-public-endpoints.md) | Completed |
| 3 | [Form đăng ký (tenant-web)](phase-03-tenant-register-form.md) | Completed |
| 4 | [Vendor-web: cấu hình câu hỏi và chi tiết đơn](phase-04-vendor-config-and-detail.md) | Completed |
| 5 | [Kiểm thử và tài liệu](phase-05-verify-docs.md) | Completed |

## Vòng rà chất lượng sau khi làm xong (2026-12-02)

Đã sửa các điểm rà soát tìm ra:

- **Gọi mạng trong transaction:** tra tỉnh/phường và kiểm tra câu trả lời chuyển sang `ApplicationSubmissionService` (không transactional), chạy trước khi mở transaction ghi của `TenantApplicationService.submit(request, profile)`.
- **Năm theo giờ Việt Nam:** server tính năm bằng `CONTRACT_ZONE` (Asia/Ho_Chi_Minh), form dùng `currentYearInVietnam()`; hết lệch 7 giờ đầu ngày 1/1.
- **Kiểu lưu riêng:** `StoredApplicationAnswer` (bỏ qua trường lạ, chỉ được thêm trường, không đổi tên hay xóa) tách khỏi `ApplicationAnswerResponse`; JSON hỏng được ghi log và coi như không có câu trả lời thay vì lỗi 500.
- **Ghi đồng thời:** thêm, kích hoạt, đổi thứ tự câu hỏi đọc danh sách qua `lockAllLive()` (khóa ghi), nên giới hạn 10 câu và thứ tự không bị lệch khi hai admin thao tác cùng lúc.
- **Thông báo giới hạn:** thêm `APPLICATION_QUESTION_LIMIT_REACHED`, `APPLICATION_QUESTION_INVALID`, `APPLICATION_QUESTION_NOT_FOUND` vào danh mục lỗi dùng chung (EN và VI).
- **Form khi tải câu hỏi lỗi:** vẫn gửi được; nếu server từ chối câu hỏi form chưa hiển thị thì báo "câu hỏi đã thay đổi" và tải lại danh sách.
- **Test bổ sung:** `AdminApplicationQuestionControllerTest`, `TenantApplicationPublicEndpointsTest`, `PublicLocationControllerTest`, `SecurityConfigApplicationPublicPathsTest`, `ApplicationSubmissionServiceTest`; web: `RegistrationQuestions`, `ApplicationQuestionRow`, `ApplicationAnswersView` và các test mới của hàm thuần.

Kết quả sau vòng sửa: backend (billing, tenancy, identity, shared) 970 test, chỉ còn 3 lỗi có sẵn ở `BillingOverviewQueriesTest`; tenant-web 1232 test đạt; vendor-web 1070 test đạt; api-client 970 test đạt. Đã thử trên backend thật: thêm, bật/tắt, đổi thứ tự, xóa câu hỏi, chạm giới hạn 10 câu (thông báo tiếng Việt), từ chối một đơn mới có địa chỉ và câu trả lời. Chưa thử: duyệt một đơn mới (tạo tài khoản host, chưa có cách dọn gọn).

## Góp ý nâng cấp form đăng ký (2026-12-02)

Đã đối chiếu từng góp ý với code. **Làm:**

- Nhãn câu hỏi rút thành cụm danh từ ngắn (migration `V72`, chỉ sửa câu còn nguyên chữ seed): "Năm thành lập", "Chương trình đào tạo chính (VD: PTE, IELTS)", "Số học viên hiện tại", "Vai trò của bạn", "Mục đích sử dụng nền tảng", "Website hoặc trang mạng xã hội". Câu "lĩnh vực hoạt động" trùng với Loại tổ chức nên đổi thành "Chương trình đào tạo chính".
- Đổi "Mã tenant mong muốn" thành "Mã tổ chức mong muốn" (cùng cách gọi với màn admin) và ghi rõ trong gợi ý rằng tên đăng nhập của học viên bắt đầu bằng mã này.
- Tự gợi ý mã từ tên tổ chức (bỏ dấu, gạch nối, tối đa 32 ký tự); ngừng theo tên khi người dùng tự gõ mã, theo lại khi họ xóa trắng.
- Câu trả lời ngắn xếp 2 cột, chỉ câu dài chiếm cả hàng; câu dài đưa xuống sau các câu ngắn để không hở ô giữa form.
- Bỏ placeholder chung "Câu trả lời của bạn" ở ô văn bản; giữ ví dụ cho năm, số, link.
- Thêm dòng cạnh nút gửi: kết quả xét duyệt sẽ gửi về email công việc.

**Không làm (và lý do):**

- Bỏ chữ in hoa của nhãn: đó là kiểu chung của `FormField` cho mọi form trong app; ghi đè riêng ở đây vi phạm quy ước dùng component chung. Nếu muốn đổi, nên đổi ở `FormField` cho cả hệ thống.
- Khung tiền tố `pteprep.vn/`: mã tổ chức không phải đường dẫn, chỉ là tiền tố tên đăng nhập của học viên, nên hiển thị như URL sẽ gây hiểu nhầm.
- Kiểm tra trùng mã theo thời gian thực: cần endpoint công khai trả lời "mã này đã có chưa", cho phép dò mã đang dùng; hiện server vẫn báo trùng ngay tại ô khi gửi.
- Lời hứa "gửi thông tin đăng nhập" và "xác minh trong 1–2 ngày": hệ thống chưa xác nhận việc gửi thông tin đăng nhập, và thời hạn phản hồi là cài đặt của admin (mặc định 72 giờ), nên chỉ ghi điều chắc chắn đúng.
- Chọn nhanh dạng chip/pill (quy mô học viên, mục đích sử dụng): cần thêm kiểu câu hỏi "chọn một" có danh sách lựa chọn song ngữ và cách admin cấu hình chúng; để làm riêng nếu cần.
- Bỏ hay thêm icon cho nhóm ô liên hệ: giữ nguyên, không ảnh hưởng nội dung.
- Bố cục 2 cột có lộ trình 3 bước hoặc form 2 bước: chờ quyết định hướng; chi tiết lộ trình cần số liệu thật về thời gian xét duyệt.

## Form 2 bước (2026-12-02)

Theo lựa chọn của người giao việc, form đăng ký chia hai bước:

- **Bước 1 "Tổ chức và địa chỉ":** tên, loại, mã tổ chức, điện thoại, email, mã số thuế, tỉnh/phường, địa chỉ chi tiết. Nút "Tiếp tục" chỉ kiểm tra các trường của bước này.
- **Bước 2 "Hồ sơ xác minh":** các câu hỏi sàng lọc. Nút "Quay lại" giữ nguyên dữ liệu; nút "Gửi đơn" kiểm tra toàn bộ.
- Không có câu hỏi nào đang bật thì form chỉ còn một bước, nút gửi hiện ngay ở bước 1.
- Server từ chối một trường của bước 1 (trùng tên, mã, mã số thuế, email, địa chỉ sai) thì form quay về bước 1 và báo lỗi tại ô đó, để không có lỗi nằm ở trang người dùng không thấy.
- Chuyển bước đưa focus vào ô đầu tiên của bước mới và cuộn tới thanh bước; thanh bước có `aria-current="step"`.
- Logic chuyển bước nằm trong hàm thuần `resolveStepAction` và `stepForFailure` (có test); hook chỉ thực thi kết quả.

Kiểm tra: test auth của tenant-web 96 đạt; trên trình duyệt: Tiếp tục khi bước 1 trống giữ ở bước 1 và báo lỗi, sang bước 2 đúng, gửi khi chưa trả lời giữ ở bước 2 và báo 5 câu bắt buộc, Quay lại giữ dữ liệu, gửi thành công, trùng tên quay về bước 1 báo lỗi tại ô tên; mobile 375px không tràn ngang. Đã dọn dữ liệu thử.

## Tinh chỉnh bước 2 và placeholder cấu hình được (2026-12-02)

Theo hai góp ý tiếp theo, đã đối chiếu với code và làm:

- **Placeholder không lưu trong DB** (đã bỏ phương án cấu hình theo câu hỏi): form dùng gợi ý mặc định theo kiểu câu trả lời, nằm trong code của form.
- **Gợi ý mặc định theo kiểu:** TEXT "Nhập câu trả lời...", LONG_TEXT "Nhập mô tả chi tiết...", NUMBER "Nhập số...", YEAR "VD: 2015", URL "https://...". Kiểu chọn một dùng "Chọn một mục" cho danh sách thả.
- **Chia cột tự động** (`fullWidthQuestionIds`): LONG_TEXT, URL và nhãn dài hơn 45 ký tự luôn chiếm cả hàng; các câu ngắn liên tiếp đi cặp, cụm lẻ thì câu cuối là TEXT sẽ giãn cả hàng, NUMBER hoặc YEAR giữ nửa hàng; lưới dùng `items-start`.
- **Nhãn:** thêm hai tùy chọn mặc định tắt cho `FormField`, `Input`, `Select`, `Textarea`: `plainLabel` (chữ thường, đậm nhẹ) và `labelHint` (ghi chú xám như "(không bắt buộc)"). Các form khác không đổi. Cụm "(không bắt buộc)" hoặc "(optional)" admin lỡ gõ cuối câu hỏi được lọc để không hiện đúp.
- **Ô nhập:** YEAR tối đa 4 chữ số, NUMBER chỉ chữ số (và dấu trừ đầu), cả hai `inputMode="numeric"` và lọc ký tự khi gõ; URL dùng `type="url"`; LONG_TEXT 4 dòng.
- **Khung tĩnh:** "Bước x/2" cùng hàng tiêu đề, nhãn bước 1 chữ thường, bỏ icon email, "(không bắt buộc)" cho số điện thoại, dòng "Đã có tài khoản? Đăng nhập" ở đáy thẻ.

Kiểm tra: backend (billing, tenancy, identity, shared) 974 test, 3 lỗi có sẵn; tenant-web 1266, vendor-web 1072, ui 432, api-client 970 test đạt; typecheck và lint sạch. Trên trình duyệt: cả hai bước hiển thị đúng bảng quy tắc, bộ lọc ký tự số hoạt động, sửa ví dụ trong màn quản trị phản ánh ngay ở API công khai (đã khôi phục giá trị gốc).

## Kiểu câu hỏi "chọn một" (2026-12-02)

Thêm kiểu thứ sáu `SINGLE_CHOICE` (không thêm checkbox; select và radio chỉ là hai cách hiển thị của cùng một kiểu).

- **Dữ liệu:** migration `V73` thêm kiểu vào ràng buộc và cột `options` (JSONB) cho `application_questions`: `[{value, labelVi, labelEn}]`. Câu seed "Số học viên hiện tại" (còn nguyên chữ và kiểu seed) chuyển thành "Quy mô học viên" với 4 lựa chọn: Dưới 50, 50 – 200, 200 – 500, Trên 500. Câu "Mục đích sử dụng" giữ nguyên là văn bản dài vì câu trả lời tự do cho người kiểm định nhiều thông tin hơn; admin tự đổi được trong màn cấu hình.
- **Quy tắc ở server:** 2 đến 10 lựa chọn; nhãn bắt buộc ở cả hai ngôn ngữ, tối đa 80 ký tự; giá trị mỗi lựa chọn duy nhất (để trống thì server tự sinh, giữ nguyên khi sửa nhãn nên đơn cũ không lệch); lựa chọn gửi kèm kiểu khác bị bỏ. Đáp án phải đúng là giá trị của một lựa chọn (nhãn hay giá trị sai đều bị từ chối với `INVALID_CHOICE`).
- **Bản chụp:** đơn lưu giá trị đã chọn cùng nhãn VI và EN lúc nộp (`answerLabelVi`, `answerLabelEn`), nên sửa hay xóa lựa chọn sau này không đổi đơn đã nộp. Màn chi tiết đơn hiển thị nhãn.
- **Form đăng ký:** tối đa 5 lựa chọn thì hiện nút chọn (radio thật, bàn phím và đọc màn hình như nhóm radio, chiếm cả hàng); hơn 5 thì hiện danh sách thả (chia cột như ô ngắn).
- **Màn cấu hình:** chọn kiểu "Chọn một" thì ngăn kéo hiện bộ soạn lựa chọn (hai ô nhãn mỗi dòng, lên/xuống/xóa, thêm tối đa 10); câu mới bắt đầu với hai dòng trống.

Kiểm tra: backend (billing, tenancy, identity, shared) 984 test, 3 lỗi có sẵn của `BillingOverviewQueriesTest`; tenant-web 1275, vendor-web 1085, ui 432, api-client 970 test đạt; typecheck và lint sạch. Trên trình duyệt: server từ chối nhãn và giá trị sai, đơn hợp lệ lưu đúng giá trị và nhãn, chi tiết đơn hiện nhãn, chip chọn được và đổi màu, câu 6 lựa chọn hiện danh sách thả, sửa nhãn giữ nguyên giá trị. Đã dọn dữ liệu thử.

## Tiểu tiết cuối (2026-12-02)

- Nhãn "Chương trình đào tạo chính (VD: PTE, IELTS)" rút thành "Chương trình đào tạo chính" (migration `V74`, chỉ khi còn nguyên chữ seed). Ví dụ không chuyển sang placeholder vì placeholder không còn lưu trong DB; ô này dùng gợi ý mặc định của kiểu văn bản ngắn.
- Thanh nối ở `RegistrationSteps`: chỉ bước đầu giãn `flex-1`, bước cuối co theo nội dung, nên đường nối chạy tới tận bước 2 và mép phải thẳng hàng với badge "Bước x/2" (đo được cùng vị trí).
- Đã kiểm tra: kiểu chọn một không chọn sẵn mục nào; lỗi chỉ hiện sau khi gửi và nằm ngay dưới dải chip (`aria-invalid` bật).

## Nâng cấp màn Chi tiết đơn đăng ký (2026-12-03)

Đã đối chiếu góp ý với code và làm:

- **Thời gian:** `formatDateTime` thành `03/12/2026 · 00:01` (ngày rồi giờ, đến phút, cùng dạng với màn Mẫu bài thi); `formatElapsed` dưới 1 phút ra "Vừa xong" ("Just now") thay cho "phút này" của `Intl`. Có test, không phụ thuộc múi giờ máy.
- **Bố cục:** bỏ `DashboardCard` bọc ngoài và `max-w-6xl mx-auto`, tiêu đề và lưới hai cột nằm thẳng trên nền, cùng trục với breadcrumb.
- **Nút:** Duyệt hồ sơ và Từ chối dùng `Button` của `@pte/ui` (primary và danger outline) thay cho lớp `bg-blue-600` tự viết, nên đúng token màu chủ đạo.
- **Nhãn:** cả ba phần dùng một kiểu chữ thường (`text-xs font-medium text-slate-500`); lý do chọn chữ thường là câu hỏi do admin viết có thể dài.
- **Câu trả lời sàng lọc:** lưới 2 cột; chỉ văn bản dài và đường dẫn chiếm cả hàng.
- **Cột phải:** tách thành `ApplicationReviewSidebar` (cũng để `ApplicationInfoSections` xuống còn 174 dòng); đường nối dọc giữa hai chấm timeline; dòng đối chiếu mở cổng `dangkykinhdoanh.gov.vn` ở tab mới (`↗`).
- **Nhãn câu hỏi:** `V75` đổi "Vai trò của bạn" thành "Vai trò / Chức vụ" (chỉ khi còn nguyên chữ seed).
- **"lt50":** dữ liệu đã đúng (lưu `lt50` kèm nhãn "Dưới 50"); màn hình hiện giá trị thô là bản vendor-web cũ chưa tải lại, bản hiện tại hiển thị nhãn.

Phát hiện thêm (chưa sửa): thẻ Kiểm tra thẩm định luôn hiện xanh "MST định dạng hợp lệ" dù hệ thống không kiểm tra định dạng mã số thuế (ví dụ "MST12345622" vẫn xanh); mốc "72h" của thanh SLA là số cố định dù thời hạn phản hồi là cài đặt của admin.

Sau đó (2026-12-03): bỏ dòng xanh "MST định dạng hợp lệ" ở thẻ Kiểm tra thẩm định vì hệ thống không kiểm tra định dạng mã số thuế (mã số thuế hiện chỉ được kiểm tra bắt buộc, tối đa 64 ký tự, chuẩn hóa dấu cách và gạch, không trùng; việc đối chiếu làm tay qua liên kết cổng doanh nghiệp). Thanh SLA lấy độ dài cửa sổ từ chính đơn (`slaWindowHours`: từ lúc nhận đến `responseDueAt`) thay cho số 72 cố định; đã thử đổi cài đặt thời gian phản hồi 72 xuống 48 thì thanh hiện "47h / 48h", rồi khôi phục 72.

Tinh chỉnh tiếp (2026-12-03): thêm khoảng cách dưới mốc "Đã tiếp nhận đơn" (`pb-5`) để đường nối timeline dài hơn; dòng tra cứu ở thẻ Kiểm tra thẩm định dùng màu liên kết (`text-blue-600 hover:underline`). Địa chỉ tra cứu lấy từ biến môi trường `NEXT_PUBLIC_TAX_LOOKUP_URL` (mặc định `https://thuvienphapluat.vn/ma-so-thue`; chỉ nhận địa chỉ http hoặc https, giá trị khác bị bỏ và dùng mặc định; đọc lúc build nên đổi xong phải build lại), có tài liệu trong `apps/vendor-web/.env.example`. Câu chữ đổi thành "Tra cứu mã số thuế để đối chiếu" vì trang đích không còn là cổng doanh nghiệp quốc gia.

## Hồ sơ đăng ký trên màn Tổ chức (2026-12-03)

Màn chi tiết Tổ chức (tab "Thông tin tổ chức") có thêm ô **Địa chỉ** trong nhóm Tổ chức (dưới Mã số thuế) và nút **Xem hồ sơ đăng ký** ở góc tiêu đề, dẫn tới đơn đăng ký gốc. Không có thẻ riêng và không hiện câu trả lời ở đây (xem ở màn đơn). Không đổi API: tổ chức và đơn đăng ký dùng chung mã định danh nên màn Tổ chức gọi API đơn đăng ký có sẵn (`applicationRecordOf`). Ô địa chỉ và nút ẩn khi không có gì để hiện (tổ chức do admin tạo trực tiếp, tổ chức nộp đơn trước khi có địa chỉ và câu hỏi) hoặc khi người xem không có quyền đọc đơn. Địa chỉ là bản chụp lúc nộp đơn, không phải địa chỉ hiện tại Host tự sửa.

## Chi tiết tổ chức (vendor-web): đồng bộ giao diện với màn hồ sơ đăng ký

- `PageHeader` (tên + trạng thái + chip mã tổ chức + nút "Xem hồ sơ đăng ký"), bỏ card bao ngoài; `Tabs variant="minimal"` chỉ hiện khi có hơn một tab; bỏ tiêu đề lặp "Thông tin tổ chức".
- Loại tổ chức hiện nhãn (`organizationType.ts`, nhận cả `training-center` lẫn `TRAINING_CENTER`), giới hạn hiện "50 học viên" (`tenantInfoCopy.ts`).
- Lưới 2 cột: Loại tổ chức | Mã số thuế (copy); Địa chỉ full-width; ID tổ chức | Mã tổ chức (copy) ở cuối. Nhãn sentence-case, giá trị `font-medium text-slate-900`, icon ở tiêu đề mục (`TenantInfoSections.tsx`).
- `CopyButton` tách dùng chung với màn hồ sơ. Không làm thanh dùng/giới hạn vì backend chưa có số học viên đang hoạt động (`seatsUsed` là placeholder).
- Test: vendor-web 1121 pass, tsc/eslint sạch.

### Tab "Thông tin quản trị viên" khớp tab 1
- `_LoginAccountDetails.tsx` thay `DetailGroup`: nhãn sentence-case, giá trị `font-medium text-slate-900`, icon mục (Tài khoản = người, Bảo mật/Định danh = khiên); bỏ tiêu đề lặp "Tài khoản quản trị tổ chức"; nút "Đặt lại mật khẩu" (icon `KeyIcon` mới trong `@pte/ui`) căn phải cùng hàng tiêu đề "Tài khoản".
- Họ và tên trống (API trả null) → "Chưa cập nhật" xám (trước đó còn làm crash trang vì `.trim()` trên null).
- Đổi mật khẩu lần đầu: pill "Bắt buộc đổi" (vàng) / "Đã hoàn tất" (xanh). "Thông tin kỹ thuật" → "Định danh".
- Email, Tên đăng nhập (mono), ID người dùng có nút copy. Nút "Xem hồ sơ đăng ký" thêm `gap-1.5`.

### Cài đặt nền tảng: tách 2 tab
- `PlatformSettingsPage.tsx`: `PageHeader` + `Tabs variant="minimal"` ("Tham số hệ thống" | "Câu hỏi đăng ký"), nhớ tab đang chọn. Hai panel đều được mount, tab không đang xem chỉ `hidden`, nên chuyển tab không mất thay đổi chưa lưu.
- `PlatformSettingsView` bỏ header; `ApplicationQuestionsSection` bỏ tiêu đề lặp (đã có tên tab).
- Chưa làm (góp ý còn lại): card riêng từng nhóm, sticky bar lưu, cột số thẳng trục, chip quy đổi, drag-and-drop thứ tự câu hỏi, xác nhận khi tắt AI.

### Cài đặt nền tảng: 4 nhóm góp ý còn lại
1. **Lưu:** mỗi nhóm tham số là một card riêng (bỏ accordion); ghi chú "Giá trị mới chỉ áp dụng…" nằm trong card Thương mại; thanh lưu nổi `sticky bottom-4` chỉ hiện khi có thay đổi ("Bạn có N thay đổi chưa lưu" + Hủy + Lưu); "Khôi phục mặc định" lên góc phải, có hộp xác nhận (chỉ điền giá trị, chưa lưu).
2. **Ô số:** cụm nhập `sm:w-60`, đơn vị `w-32` cố định → đường phân cách thẳng; số căn phải `tabular-nums`; chip quy đổi cho mọi ô thời gian (`settingTimeConversion.ts`: giây→phút, phút→giờ, giờ→ngày; bản đồ đơn vị `PLATFORM_SETTING_TIME_UNITS` tách khỏi presentation vì `useAdminCopy` dịch mọi chuỗi); màu icon theo nhóm (AI xanh dương, Kỳ thi xanh lá, Thương mại hổ phách); hover hàng; vùng cài đặt full-width (bỏ `max-w-5xl` vì để trống bên phải, lệch với header/tab).
3. **Câu hỏi:** tay nắm kéo thả + số thứ tự 01–06 (kéo = N lần "chuyển 1 bước" vì API chỉ có move UP/DOWN); icon ↑/↓ cho menu (đã disable ở đầu/cuối); bỏ chữ "Đang hiện trên form", chỉ hiện chip "Đang ẩn"; nhãn `EN`/`VI` trước dòng bản dịch.
4. **Rào chắn AI:** `offWarning` trên "Chấm thi"/"Chấm luyện tập": tắt → hàng nền `bg-amber-50/40`; bấm Lưu có công tắc này chuyển từ bật sang tắt → hộp xác nhận nêu phạm vi ảnh hưởng.

### Thêm/Sửa câu hỏi: Drawer → Modal
- `_ApplicationQuestionModal.tsx` (thay Drawer): `Modal size="lg"`, thân cuộn trong khung 90vh, header/footer đứng yên (khi có 10 lựa chọn vẫn thao tác được).
- 2 ô câu hỏi đổi `Textarea` → `Input` một dòng (giới hạn 500 ký tự giữ nguyên); nhãn `plainLabel` (chữ thường) cả ở danh sách lựa chọn; 2 checkbox → 2 công tắc (`_QuestionSwitchRow.tsx`) trong khung `bg-slate-50`; nút "Thêm câu hỏi" / "Lưu thay đổi" theo ngữ cảnh.
- **Không làm** ô placeholder VI/EN: đã chốt không lưu placeholder dưới DB (cột bị bỏ, nhãn câu hỏi được rút gọn qua V74/V75); thêm lại cần migration + đổi form đăng ký, ngược quyết định đó.
- Lựa chọn của kiểu "Chọn một" là song ngữ: mỗi lựa chọn có nhãn VI + EN, giá trị lưu `o<8hex>` sinh ở server và giữ ổn định khi sửa.

### Tinh chỉnh cuối trang Cài đặt nền tảng
- Nút "Khôi phục mặc định" lên cùng hàng thanh tab, căn phải (portal vào slot của `PlatformSettingsPage`, chỉ hiện ở tab Tham số); công tắc AI căn phải thẳng cột với ô số.
- Modal câu hỏi: 2 ô câu hỏi có gợi ý tĩnh "VD: Năm thành lập" / "VD: Year founded". Ô "Gợi ý nhập liệu" của câu trả lời vẫn không làm: form đăng ký đã có placeholder theo kiểu câu trả lời (`placeholderFor` trong `registrationLayout.ts`), không cần cột DB.
