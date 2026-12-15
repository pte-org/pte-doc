# Phase 4: Màn hiển thị, trang Về PTE, nghiệm thu

Phụ thuộc: phase 2, 3.

## Chỗ đang viết sẵn công thức

| Màn | Việc |
|---|---|
| vendor-web, tab Tổng quan của dạng bài | Hiện công thức và kiểu làm tròn của phiên bản đang xem |
| vendor-web, "Thử tính điểm" → Một câu | Các bước theo công thức: thay số vào chuỗi công thức → kết quả → làm tròn |
| tenant-web, màn giám khảo | Hiện công thức đã thay số, lấy từ `ScoreTrace` |
| tenant-web, trang Về PTE (khung chỉnh từng dạng) | Xem dưới |
| pte-practice, hướng dẫn và xem lại bài | Rà chữ nói về cách tính; sửa nếu viết cứng |

## Trang Về PTE

- API công khai `POST /api/v1/scoring-rubrics/active/item-scores`: nhận một lô `{dạng bài, điểm tiêu chí, số từ}`, trả điểm và công thức của bản **đang kích hoạt**. Giới hạn số phần tử và kích thước body; thêm vào danh sách công khai trong `SecurityConfig` cạnh `active/evaluate` của công thức kỹ năng.
- `useScoreLab` / `labScoring.ts` lấy điểm dạng "traits" từ API này thay vì tự cộng; các dạng chấm theo đáp án giữ nguyên.
- Mức tối đa trên khung lấy theo rubric đang kích hoạt, không lấy số viết sẵn trong `labItems.ts`.
- Câu chữ "điểm đạt ÷ điểm tối đa" đổi thành công thức thực tế, hoặc nói chung chung khi dạng bài có công thức riêng.

## Tài liệu

Cập nhật `pte-doc` phần cách tính điểm: bỏ trọng số tiêu chí, thêm công thức theo dạng bài, các chặn khi lưu.

## Nghiệm thu trên trình duyệt (người dùng làm)

Build lại `app`, `web-vendor`, `web-tenant`, `web-practice`.

1. Rubric đang kích hoạt: thử tính một câu Read Aloud, điểm như trước.
2. Tạo nháp, đổi Read Aloud sang Tuỳ chỉnh: điểm chưa đổi.
3. Nhân đôi Phát âm, chạy thử ra số mong đợi.
4. Thử công thức chia cho 0 và công thức ra 150: không lưu được, có ví dụ.
5. Đổi làm tròn, xem số ở mô phỏng.
6. Kích hoạt; host tạo kỳ thi và **sinh đề sau khi kích hoạt** (template nào cũng được, nhờ phase 5), giám khảo chấm một câu: điểm khớp mô phỏng.
7. Kỳ thi **sinh đề trước khi kích hoạt** vẫn chấm theo cách cũ. Kỳ thi sinh đề trước khi có phase 5 (như session 5) vẫn theo ghim của template.
8. Trang Về PTE cho cùng điểm với mô phỏng.

## Hoàn thành khi

Tám bước trên đạt và toàn bộ test tự động đạt.

## Execution Log

2026-12-15. Mockup bốn màn hình được duyệt trước khi code.

Khác plan:

- Màn giám khảo **bỏ hẳn dòng công thức** thay vì hiện công thức đã thay số (người dùng chọn: giám khảo chỉ chấm tiêu chí).
- Có thêm `GET /api/v1/scoring-rubrics/active/item-rules` (mức tối đa, cổng, công thức, kiểu làm tròn) cạnh `POST .../item-scores`; API điểm chỉ trả điểm và cổng.
- Dạng đúng/sai một tiêu chí (Answer Short Question) chỉ hỏi máy chủ khi được đặt công thức riêng.
- pte-practice: chữ đã chung chung, không sửa.
- Chip thang điểm và cổng trong phần "Quy tắc chấm của từng dạng câu" vẫn theo Score Guide; chỉ dòng công thức theo phiên bản đang kích hoạt.

### Errors Encountered

- Vitest chạy từ đường dẫn `d:/` chữ thường: hàng loạt lỗi `Cannot read properties of null (reading 'useState')`.
- `scoreLab.test.ts`: Describe Image ra 114 thay vì 100.
- `perf.test.ts` (questiongeneration) vượt ngưỡng 1 ms khi chạy cả bộ.

### Root Cause

- Lỗi môi trường đã biết: hai bản React do khác chữ hoa/thường ổ đĩa.
- Test chọn "làm tốt nhất" theo mức tối đa viết sẵn, không theo mức của phiên bản; app thì kẹp trước khi gửi.
- Test đo thời gian, nhạy với tải máy; không liên quan thay đổi này.

### Resolution

- Chạy từ `D:/`.
- Test kẹp lựa chọn theo mức tối đa như app.
- Chạy riêng `perf.test.ts`: đạt.

### Test Results After Fix

- pte-api: 6320 test, 0 lỗi, 0 fail, 106 bỏ qua (không chạy IT).
- api-client: 1003/1003, `tsc` sạch.
- tenant-web: 1282/1282, `tsc` sạch, eslint 0 lỗi.
- vendor-web: 1265/1266 khi chạy cả bộ, test còn lại đạt khi chạy riêng; `tsc` sạch, eslint 0 lỗi.
- Chưa kiểm tra trên trình duyệt (người dùng làm, 8 bước ở trên).

