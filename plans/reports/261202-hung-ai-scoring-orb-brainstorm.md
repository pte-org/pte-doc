# Brainstorm: Màn hình chờ AI chấm điểm (quả cầu ánh sáng)

**Date:** 2026-12-02

## Ideas Explored
- **CSS thuần** (chọn): quả cầu bằng gradient, chỉ animate `transform` và `opacity`. Nhẹ, đổi màu theo giao diện.
- **Nhúng mp4:** khoảng 250 KB, có nền đen, phải giải mã liên tục, chưa rõ bản quyền.
- **Canvas/WebGL:** giống video nhất nhưng nặng trên máy yếu.

## User's Direction
- Giống video mẫu (quả cầu xanh phát sáng) nhưng "phù hợp với tone màu của web" và không gây chậm hệ thống.
- Khung "Phần chấm của AI" lúc đang chấm phải khác màu lúc có điểm: "tone hồng là điểm thấp, tone xanh lá cây là điểm cao".
- Lo ngại: "nếu chấm đồng loạt có sập hệ thống không?"

## Findings
- Khung kết quả hiện luôn một màu hồng tím (`--review-result-tone` trong `review.css`), không theo điểm. Hàm `scoreTone` (low/mid/high/none) đã có sẵn cho huy hiệu điểm.
- Chấm đồng loạt: mỗi instance chấm tối đa 3 câu cùng lúc (`practice.scoring.concurrency`), phần còn lại chờ ở RabbitMQ. Chưa thử tải thật.

## Open Questions
- Không có câu nào chặn việc lập kế hoạch giao diện.
- Có sửa cách tính thời gian chờ khi nhiều học viên chấm cùng lúc không (pte-api, việc riêng).

## Risks
1. Nhiều học viên chấm cùng lúc: thời gian chờ dự kiến chỉ tính hàng của một mock test, không tính cả hệ thống. Câu chờ quá 100 giây bị gửi lại xuống cuối hàng một lần, chờ tiếp quá 180 giây thì báo lỗi `TIMED_OUT` dù AI chưa chấm. Hai mốc này được kiểm khi học viên mở hoặc poll kết quả.
2. AI gateway (model miễn phí) có thể giới hạn lượt gọi. Sau 5 lỗi tạm thời liên tiếp, hệ thống ngừng gọi 60 giây và các câu đến lượt trong lúc đó bị lỗi.
3. Nhiều quả cầu cùng lúc trên một trang làm tăng tải máy học viên, nên mỗi màn hình chỉ hiện một quả.
