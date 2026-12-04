# Spec: Lọc câu theo nhóm ở trang "Bài làm của bạn"

**Date:** 2026-12-03
**Status:** Ready

## Problem Statement
Bài dài (mock test hơn 60 câu) khó tìm các câu chưa làm hoặc chưa chấm, vì chú thích Đã chấm / Đã làm / Chưa làm chỉ để nhìn.

## User Stories
- **[P1]** Là học viên, tôi muốn bấm một mục chú thích để chỉ xem các câu thuộc nhóm đó.
  Accepted when: bấm "Chưa làm" thì hàng số chỉ còn câu chưa làm.
- **[P1]** Là học viên, tôi muốn bật nhiều nhóm cùng lúc.
  Accepted when: bật "Chưa làm" và "Đã làm" thì hàng số có câu của cả hai nhóm, theo thứ tự câu.
- **[P1]** Là học viên, tôi muốn quay lại xem tất cả.
  Accepted when: tắt hết các nút thì hiện đủ các câu.

## Functional Requirements
1. FR-01: Ba mục chú thích là nút bật/tắt độc lập, kèm số câu của nhóm, ví dụ "Chưa làm (17)". Nhóm 0 câu không bấm được, trừ khi đang bật (để còn tắt được).
2. FR-02: Mới mở trang thì chưa bật nút nào. Không bật nút nào nghĩa là hiện tất cả.
3. FR-03: Câu ngoài nhóm bị ẩn khỏi hàng số. Số thứ tự câu giữ nguyên.
4. FR-04: Nút Trước/Sau và vị trí "n / tổng" chỉ tính các câu đang hiện.
5. FR-05: Khi bật hoặc tắt nút, nếu câu đang xem không thuộc nhóm đang lọc thì chuyển sang câu đầu tiên đang hiện.
6. FR-06: Câu đang xem đổi nhóm (ví dụ vừa chấm xong) vẫn ở lại cho tới khi học viên chuyển câu hoặc đổi bộ lọc.
7. FR-07: Nhóm của câu dùng cách phân loại đang tô màu hàng số: có điểm là Đã chấm, đã nộp mà chưa có điểm là Đã làm, còn lại là Chưa làm.

## Non-Functional Requirements
- Performance: lọc trên dữ liệu đã tải, không gọi thêm API.
- Accessibility: nút có `aria-pressed`, dùng được bằng bàn phím, trạng thái bật không chỉ phân biệt bằng màu.

## Success Criteria
- [ ] Cả 8 cách bật/tắt ba nút hiện đúng câu, đúng số đếm.
- [ ] 0 request mới khi bấm nút lọc.
- [ ] Dùng được ở màn hình rộng và màn hình dưới 900 px, cả light và dark mode.

## Out of Scope
- Nhớ bộ lọc sau khi tải lại trang.
- Lọc theo kỹ năng hoặc dạng bài.
- Thay đổi pte-api.

## Assumptions
- Câu chấm lỗi hoặc đang chấm được xếp vào Đã làm, như màu hàng số hiện tại.
