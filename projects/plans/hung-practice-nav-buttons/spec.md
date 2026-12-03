# Spec: Vị trí và thứ bậc các nút điều hướng ở pte-practice

**Date:** 2026-12-03
**Status:** Ready

## Problem Statement
Trong phòng luyện tập, nút đi tới nằm bên trái và "Trước" nằm bên phải, ngược với trang xem lại và với `hung-practice-ux-redesign/design.md`. Nhiều nút phụ ("Nộp bài", "Tiêu chí") nổi ngang hoặc hơn nút chính.

## User Stories
- **[P1]** Là học viên, tôi muốn nút đi tới luôn ở góc phải và "Trước" luôn ở góc trái.
  Accepted when: phòng luyện tập và trang xem lại có cùng thứ tự trái sang phải.
- **[P1]** Là học viên, tôi muốn nhìn ra ngay nút cần bấm tiếp theo.
  Accepted when: thanh dưới có tối đa một nút nền xanh đặc, và "Nộp bài" cả phiên không cùng kiểu với nó.
- **[P2]** Là học viên, tôi muốn chữ trên nút dễ đọc ở light mode.
  Accepted when: chữ trắng trên nút chính đạt từ 4.5:1 trên toàn bộ nút.

## Functional Requirements
1. FR-01: Thanh dưới phòng luyện tập: "Trước" ở trái; "Bỏ qua" rồi nút đi tới ("Tiếp theo", "Kiểm tra", "Nộp câu trả lời") ở phải. Không có "Trước" thì các nút phải vẫn ở góc phải.
2. FR-02: Nút đi tới luôn nền xanh đặc, kể cả "Tiếp theo" khi xem lại câu cũ.
3. FR-03: "Trước" và "Bỏ qua" là nút viền.
4. FR-04: "Nộp bài" cả phiên luôn là nút viền chữ xanh, vì thanh dưới luôn có nút đi tới hoặc "Bỏ qua". Hộp xác nhận giữ nguyên.
5. FR-05: Trang xem lại: "Next" nền xanh đặc, "Previous" nút viền, "Tiêu chí" nút viền nhỏ.
6. FR-06: Trang xem lại: chú thích các nhóm câu canh ngang hàng số câu, không đẩy hàng số xuống dưới.
7. FR-07: Nút điều hướng ở hai trang bo tròn hết cỡ, cao 44px, cùng độ đậm chữ 600.
8. FR-08: Light mode: nền nút chính là xanh phẳng `#0b70c0`. Token `--action-*` vẫn trùng pte-web, chỉ ghi đè `--primary-action-gradient` như đã làm ở dark.

## Non-Functional Requirements
- Accessibility: thứ tự phím Tab trùng thứ tự nhìn thấy từ trái sang phải.
- Performance: chỉ đổi markup và CSS, không gọi thêm API.

## Success Criteria
- [ ] Mỗi trạng thái của thanh dưới (chưa trả lời, đã trả lời, đang chấm, đã chấm, xem lại câu cũ) có tối đa 1 nút nền xanh đặc.
- [ ] Nút chính đạt từ 4.5:1 ở light và dark, cả khi rê chuột.
- [ ] Đúng ở 1440px, 900px và 390px; các nút không chồng nhau, không tràn ngang.
- [ ] Typecheck, lint và test hiện có không thêm lỗi mới.

## Out of Scope
- Thanh dưới dính đáy màn hình.
- Thay đổi luật nộp, bỏ qua hoặc chuyển câu.
- pte-web, pte-app, pte-api.

## Assumptions
- Nhóm chấp nhận màu nút chính của pte-practice khác pte-web ở cả light và dark.
