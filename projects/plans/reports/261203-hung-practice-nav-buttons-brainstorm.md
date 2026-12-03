# Brainstorm: Vị trí và thứ bậc các nút điều hướng ở pte-practice

**Date:** 2026-12-03

## Ideas Explored
- **A. Chỉ đổi vị trí:** nhanh, nhưng "Nộp bài" và "Tiêu chí" vẫn nổi quá.
- **B. Vị trí và thứ bậc nút** (chọn): hai trang thống nhất, mỗi thanh dưới một nút chính.
- **C. Thanh dưới dính đáy như thi thật:** che nội dung ở màn thấp, phải chỉnh mobile.
- **Màu light:** xanh phẳng `#0b70c0` (chọn), hoặc giữ dải chuyển màu của pte-web với mép phải ước tính khoảng 3.7:1.

## User's Direction
- Hung nhờ đánh giá màu và vị trí, sau đó nhờ đề xuất.
- Hung chọn hướng B và xanh phẳng cho light.

## Open Questions
- Không có.

## Risks
1. Học viên quen vị trí cũ có thể bấm nhầm trong thời gian đầu.
2. Màu nút chính khác pte-web; test `button-palette` chỉ so token `--action-*` nên không báo điều này.
3. Nút đi tới đổi nhãn theo trạng thái; cần xem đủ 5 trạng thái của thanh dưới.
