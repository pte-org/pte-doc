# Rà soát Report 7 dựa trên khung của một bản Report 7 đã được duyệt

- Ngày: 2026-12-12
- Của mình: `pte-doc/defense/Report/Report7_Final_Project_Report.docx`. Bản rà soát này đã gồm các sửa 🔴 chưa commit.
- Bản tham chiếu: Report 7 của một nhóm khác đã được thầy cô duyệt. **Chỉ dùng để so khung, hình thức và cách trình bày.** Nội dung dự án của nhóm đó không liên quan nên không đưa vào đây.
- Trạng thái: **chỉ là báo cáo. Chưa sửa docx.** Hùng duyệt mục nào thì mình sửa mục đó.

## 0. Kết luận nhanh

Report của mình dùng cùng template với bản tham chiếu: cùng 6 phần (I–VI) và cùng tên mục cấp 1–2. **Khung báo cáo không sai.**

Những điểm cần cải thiện là lỗi hoặc thiếu sót **của chính report mình**:

1. FR ở phần III.3 thiếu `Data requirement`, `Validation` và `Business rules`.
2. FE-01 Login chỉ có 1 FR và không khớp với R4.
3. Installation Guide gần như không có ảnh.
4. Một số lỗi hình thức: mục lục, ngắt trang, lề, đánh số mục, heading.

Ký hiệu mức ưu tiên:

- 🔴 nên sửa.
- 🟠 nên làm nếu kịp.

---

## 1. Hình thức và bố cục

| # | Mức | Vấn đề trong report của mình | Đề xuất sửa |
|---|---|---|---|
| 1.1 | 🔴 | Mục lục là `TOC \o "1-2"`, chỉ hiện 2 cấp. Người chấm không thấy FE-01…FE-24 và các mục con. Bản đã duyệt hiện tới cấp 3. | Đổi sang `\o "1-3"` rồi Update Field |
| 1.2 | 🔴 | Acknowledgement và Definition and Acronyms nằm chung trang 15 | Chèn page break trước "Definition and Acronyms" |
| 1.3 | 🔴 | Lề không đồng nhất. 9 section có 3 kiểu lề: 0.75" ×4, 0.79" ×2, 1" ×3. | Đặt tất cả về 1". Số trang sẽ tăng một chút. |
| 1.4 | 🔴 | III.5.4 thiếu mục 5.4.5: số nhảy từ 5.4.4 sang 5.4.6 | Đánh số lại, hoặc bổ sung 5.4.5 nếu trước đây bị xoá nhầm |
| 1.5 | 🔴 | "5.4.8 Requirement acceptance checklist" đang là Heading 3, còn các mục cùng cấp là Heading 4 | Đổi sang Heading 4 |
| 1.6 | 🟠 | References xuất hiện 2 lần: "I.7 References" và "VII. Appendix > 1. References" | Giữ VII, xoá I.7 |
| 1.7 | 🟠 | Một số mục dùng Heading 3 nhưng không có số: "Why is PTEPrep the solution?" (I.4), và "Step 1 … Step 8", "Check the installation", "Common problems" (VI.2.2). Khi mục lục chuyển sang 3 cấp, các dòng này sẽ lệch hàng. | Đổi sang Heading 4 hoặc chữ đậm thường |
| 1.8 | 🟠 | Bìa ghi "- Ho Chi Minh City, 12/2026 -" | Đổi thành "- Ho Chi Minh City, December 2026 -" |

### 1b. Font chữ, cỡ chữ, canh lề, giãn dòng

Số liệu dưới đây đo trực tiếp từ `document.xml` và `styles.xml` của Report 7. Không tính trang bìa và mục lục.

| # | Mức | Hạng mục | Hiện trạng | Đề xuất |
|---|---|---|---|---|
| 1.9 | ✅ | Font chữ | Toàn bộ là **Arial**, kế thừa từ style mặc định. Không có run nào đặt font khác. | Giữ nguyên |
| 1.10 | 🔴 | **Cỡ chữ đoạn văn không thống nhất giữa các phần** | Phần I: **14pt**, khoảng 126 đoạn. Phần II–V và VII: **11pt**. Phần VI: **12pt**, khoảng 200 đoạn. Acknowledgement: 11pt. Có vài đoạn lẻ 13pt. Đọc liền sẽ thấy rõ chữ to nhỏ khác nhau giữa các phần. | Đưa toàn bộ đoạn văn về **Arial 11pt**, bằng cỡ của style Normal và các phần II–V. Chỉ cần sửa Phần I (14 → 11) và Phần VI (12 → 11) bằng cách xoá cỡ chữ gán trực tiếp để kế thừa từ style. |
| 1.11 | 🔴 | **Canh lề đoạn văn không thống nhất** | Phần IV: **canh đều hai bên (justify)**, khoảng 151 đoạn. Các phần khác: **canh trái**. Riêng III.1 và III.5 có khoảng 11 đoạn justify lẫn vào. | Chọn một kiểu cho cả tài liệu. Đề xuất **canh trái** cho mọi đoạn văn thường, vì đa số tài liệu đang như vậy và chỉ phải đổi khoảng 160 đoạn. Nếu Hùng thích justify thì đổi ngược lại khoảng 1.300 đoạn. Cả hai cách đều làm bằng script. |
| 1.12 | 🟠 | **Cỡ chữ trong bảng không đều** | Bảng ở phần I, II, III, V, VI: **11pt**. 42 bảng của phần IV (class specification…): **9pt**, hơi nhỏ khi in. | Theo bản đã duyệt (bảng gần như toàn bộ 11pt): đưa bảng phần IV lên **11pt**. Riêng bảng nào quá rộng mà bị vỡ thì giữ 10pt và báo lại. |
| 1.13 | 🟠 | **Khoảng cách quanh heading quá sát** | Heading 2, 3, 4: cách trên chỉ **2pt**, cách dưới **0pt**, nên dính sát đoạn văn trên và dưới. Heading 1: trên 12pt, dưới 0pt. | Heading 1: trên 18pt, dưới 6pt. Heading 2: trên 12pt, dưới 6pt. Heading 3 và 4: trên 10pt, dưới 4pt. Chỉ sửa trong `styles.xml`, áp dụng cho cả tài liệu, không đụng tới từng đoạn. |
| 1.14 | 🟠 | Cỡ chữ heading | H1 16pt, H2 13pt, H3 12pt. H4 không đặt cỡ nên ra 11pt, bằng chữ thường; chỉ có in đậm để phân biệt. | Đặt H4 = 11.5pt hoặc 12pt, đậm, để khác chữ thường. H1–H3 giữ nguyên. |
| 1.15 | 🟠 | Style mục lục | TOC 1 (cấp 1) 11pt, TOC 2 (cấp 2) **12pt**. Cấp con đang to hơn cấp cha. | TOC 1 11pt đậm, TOC 2 11pt, TOC 3 11pt thụt vào. Sửa trong style. |
| 1.16 | ✅ | Giãn dòng | Đa số đoạn 1.15 (276), style Normal 1.08 (259), vài đoạn lẻ 1.1 / 1.0 | Giữ 1.15. Xoá giãn dòng gán trực tiếp ở các đoạn lẻ để chúng kế thừa style. |
| 1.17 | — | Lề trang | Xem mục 1.3 | Đưa về 1" (2.54 cm) cả 4 phía cho mọi section |

**Quy chuẩn đã chốt (theo bản đã duyệt, Hùng xác nhận 2026-12-12):**

- Arial; đoạn văn 11pt, canh trái, giãn dòng 1.15, cách dưới 8pt.
- Bảng 11pt, kể cả bảng phần IV (bảng quá rộng thì cho phép 10pt).
- Heading 16 / 13 / 12 / 11.5pt, đậm, có khoảng cách trên và dưới như mục 1.13.
- Lề 1" mọi phía.

Mình sửa toàn bộ bằng script trên bản sao. Sau đó render PDF và chụp vài trang tiêu biểu để Hùng xem trước rồi mới ghi đè.

## 2. Phần đầu

| # | Mức | Vấn đề | Đề xuất |
|---|---|---|---|
| 2.0 | 🔴 | **Report chưa có tên GVHD2.** Trang bìa chỉ ghi Supervisor: Lâm Hữu Khánh Phương; dòng "Ext Supervisor" để trống. Acknowledgement chỉ cảm ơn GVHD1. Tên "Lê Vũ Trường" không xuất hiện ở report nào (R1–R7). | Trang bìa: dòng Supervisor ghi cả hai GVHD. Không đưa GVHD2 vào ô "Ext Supervisor", vì ô đó dành cho người hướng dẫn ngoài trường.<br>• Lâm Hữu Khánh Phương<br>• Lê Vũ Trường<br>Áp dụng cho bìa R1–R7. |
| 2.1 | 🟠 | Acknowledgement ngắn: 3 đoạn, khoảng 630 ký tự. Hiện chỉ cảm ơn GVHD1. | Viết lại khoảng 5–6 đoạn:<br>(1) cảm ơn GVHD1 **Mr. Lâm Hữu Khánh Phương**;<br>(2) cảm ơn GVHD2 **Mr. Lê Vũ Trường** (bộ môn Toán);<br>(3) cảm ơn các thầy cô phản biện qua các buổi review;<br>(4) cảm ơn bộ môn SE / nhà trường;<br>(5) cảm ơn gia đình, bạn bè và các thành viên nhóm.<br>Tên các thầy cô phản biện chỉ ghi nếu Hùng cung cấp; không thì viết chung. |
| 2.2 | 🟠 | Bảng Definitions chưa có một số từ viết tắt đang dùng trong report: ADR, CI/CD, JDK, JSON, SSH, TLS, TTS, URL, HTTPS, CORS, RSA, PEM, VND, IELTS | Thêm các từ này vào bảng |

## 3. Phần III – SRS

### 3.1 🔴 Mỗi FR thiếu Data requirement / Validation / Business rules

FR của mình đã có `Function trigger`, `Function description` và `Screen layout`. Tuy nhiên `Function details` chỉ là văn mô tả: `Behavior / Alternate/error / Data effect / Acceptance`. Trong report:

- Không FR nào có dòng **Data requirement** (các trường nhập).
- Không FR nào có dòng **Validation** (kiểu, độ dài, ràng buộc từng trường).
- BR-xx được nhắc rải rác trong văn. Không có dòng **Business rules** riêng để nối FR với bảng III.5.1.

Template của bản đã duyệt có đủ 3 dòng này cho mọi chức năng.

**Đề xuất:** giữ nguyên phần hiện có và thêm 3 dòng vào cuối `Function details` của 98 FR. Giá trị lấy từ code của mình:

- `Data requirement:` các trường của request DTO hoặc form.
- `Validation:` lấy từ `@NotBlank`, `@Size`, `@Email`… ở pte-api và schema form ở FE.
- `Business rules:` các BR-xx liên quan.

FR không có màn hình ghi `Data requirement: none`. Mình sinh nháp từ code rồi chèn bằng script, mất khoảng nửa ngày.

### 3.2 🔴 FE-01 Login chỉ có 1 FR, và R3 không khớp R4

- R3 chỉ có **"3.2.1 Support account and session recovery (FR-ONBOARD-004)"**, gộp đăng nhập, đăng xuất, đổi mật khẩu, quên mật khẩu, gia hạn phiên và khóa tài khoản vào một câu.
- R4 (IV.3.1) lại tách thành **2 chức năng**: "Sign in and refresh the token" và "Reset a forgotten password". Một FR ở R3 đang ứng với 2 thiết kế ở R4.

**Đề xuất:** tách FE-01 thành các FR theo đúng chức năng app đang có:

1. Đăng nhập và gia hạn phiên.
2. Đăng xuất.
3. Đổi mật khẩu, gồm đổi mật khẩu tạm lần đầu.
4. Quên mật khẩu / admin hỗ trợ khôi phục.

Sau đó cập nhật bảng System Functional Overview và bảng truy vết. **Hùng chọn cách đặt mã:** `FR-ONBOARD-004a…d` hoặc `FR-AUTH-001…004`.

## 4. Phần IV – SDD

| # | Mức | Vấn đề | Đề xuất |
|---|---|---|---|
| 4.1 | 🟠 | Bảng 2.3 và ERD có 65 bảng, trong khi DB thật có 67. Còn thiếu `exam_blueprints` và `blueprint_items`. | Bổ sung 2 bảng |
| 4.2 | 🟠 | Detailed Design hiện vẽ class diagram cho mỗi chức năng, nên các chức năng cùng FE bị lặp sơ đồ. | Nếu vẽ lại class diagram theo 3 layer như cô yêu cầu, gộp thành 1 class diagram cho mỗi FE, rồi vẽ sequence cho từng chức năng |

## 5. Phần V – Testing

Không có gì cần bổ sung.

## 6. Phần VI – Release & User Guide

| # | Mức | Vấn đề | Đề xuất |
|---|---|---|---|
| 6.1 | 🔴 | Installation Guide có khoảng 9.900 ký tự nhưng **chỉ 4 ảnh**. Bản đã duyệt chụp ảnh cho từng bước cài đặt. | Chụp khoảng 15–20 ảnh cho Step 1–7: clone repo, file `.env`, `docker compose up`, log "Started PteApplication", lệnh seed, chạy web/practice, build exam client, màn hình đăng nhập đầu tiên. Phần web mình chụp được bằng Playwright; phần terminal và Windows client thì Hùng chụp sẽ chuẩn hơn. |

## 7. Đề xuất thứ tự làm

| Bước | Nội dung | Mục | Ước lượng |
|---|---|---|---|
| 1 | Sửa hình thức | 1.1–1.8 | 30 phút, làm bằng script |
| 1b | Chuẩn hoá font, cỡ chữ, canh lề, khoảng cách heading | 1.10–1.16 | 30–45 phút, làm bằng script, kèm PDF xem trước |
| 2 | Bổ sung viết tắt | 2.2 | 15 phút |
| 3 | Tách FE-01 | 3.2 | 1–2 giờ |
| 4 | Thêm Data requirement / Validation / Business rules | 3.1 | Nửa ngày |
| 5 | Ảnh cho Installation Guide | 6.1 | 1–2 giờ |
| 6 | Acknowledgement | 2.1 | 15 phút, sau khi có tên |
| 7 | 2 bảng blueprint trong R4 | 4.1 | 30 phút |

Những thay đổi ở Report 7 cũng cần áp vào report lẻ tương ứng (R3, R4, R6) để giữ đồng bộ.

## 8. Cần Hùng quyết

1. Duyệt những mục nào (theo số mục ở trên)?
2. Mã FR mới cho FE-01: `FR-ONBOARD-004a…d` hay `FR-AUTH-001…004`?
3. ~~GVHD2 thầy hay cô~~ (đã xác nhận: cả hai GVHD đều là thầy, Mr.). Tên các thầy cô phản biện (nếu muốn ghi tên trong Acknowledgement).
4. Ảnh Installation Guide: Hùng tự chụp, hay để mình chụp phần web?
5. ~~Canh lề đoạn văn~~ → **canh trái** (đã chốt, theo bản đã duyệt: gần như toàn bộ đoạn văn canh trái).
6. ~~Cỡ chữ đoạn văn~~ → **11pt** (đã chốt, theo bản đã duyệt: phần lớn các phần dùng 11pt).
