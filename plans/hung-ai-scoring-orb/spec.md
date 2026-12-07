# Spec: Màn hình chờ AI chấm điểm và màu khung theo điểm

**Date:** 2026-12-02
**Status:** Draft

## Problem Statement
Lúc AI chấm, học viên chỉ thấy các thanh xám. Khung "Phần chấm của AI" luôn màu hồng tím, nên nhìn màu không biết đang chấm, điểm thấp hay điểm cao.

## User Stories
- **[P1]** Là học viên, tôi muốn thấy quả cầu chuyển động khi AI đang chấm để biết hệ thống đang làm việc.
  Accepted when: câu ở trạng thái `SCORING` hiện quả cầu, chữ "Đang chấm" và câu nhắc; có kết quả thì quả cầu biến mất.
- **[P1]** Là học viên, tôi muốn màu khung đổi theo điểm để hiểu kết quả ngay.
  Accepted when: khung có màu theo bảng ở FR-03.
- **[P2]** Là học viên, tôi muốn thanh chấm mock test dùng cùng kiểu chờ.
  Accepted when: thanh chấm hiện một quả cầu nhỏ kèm số câu đang chấm.

## Functional Requirements
1. FR-01: Component `ScoringOrb` (vòng xoáy tím, hồng, xanh) có cỡ lớn (136 px) và nhỏ (32 px), thay `LoadingState` trong `ScoreView` và `MockTestScoringBar`.
2. FR-02: Màu theo ảnh mẫu Hung gửi ngày 02/12/2026, có bộ màu riêng cho light và dark mode.
3. FR-03: Màu khung "Phần chấm của AI":

| Trạng thái | Màu |
|---|---|
| Chưa nộp, chưa chấm | Xám trung tính |
| Đang chấm | Xanh dương (`--accent`) |
| Điểm thấp / trung bình / cao | Đỏ hồng / vàng / xanh lá, theo `scoreTone` |
| Chấm lỗi | Xám trung tính, thông báo lỗi giữ nguyên |

4. FR-04: Chữ và `role="status"` giữ nguyên; quả cầu ẩn với trình đọc màn hình.

## Non-Functional Requirements
- Performance: chỉ animate `transform` và `opacity`; không thư viện, không vòng lặp JavaScript, không thêm request; CSS thêm dưới 5 KB.
- Accessibility: đứng yên khi bật `prefers-reduced-motion`; màu không phải dấu hiệu duy nhất (vẫn có chữ và điểm).

## Success Criteria
- [ ] Quả cầu không tạo layout hay paint liên tục khi đo bằng DevTools Performance.
- [ ] Số request trong lúc chấm không đổi so với trước.
- [ ] Khung đúng màu ở mọi trạng thái của FR-03, cả light và dark mode.

## Out of Scope
- Thay đổi pte-api, gồm cách tính thời gian chờ khi nhiều học viên chấm cùng lúc.
- Bố cục khung kết quả của dạng bài chấm theo đáp án (màu khung vẫn theo FR-03).

## Assumptions
- Ngưỡng điểm thấp và cao dùng `SCORE_TONE_THRESHOLDS` hiện có.
