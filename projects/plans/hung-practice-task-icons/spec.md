# Spec: Icon dạng bài có màu theo kỹ năng

**Date:** 2026-12-03
**Status:** Approved

## Problem Statement
Icon dạng bài trong danh sách luyện tập đều một màu tối, nhìn đơn điệu và khó phân biệt nhanh các dạng.

## User Stories
- **[P1]** Là học viên, tôi muốn icon có màu theo kỹ năng để nhận ra nhanh.
  Accepted when: các dạng cùng kỹ năng dùng chung một màu và khác nhau ở hình icon.

## Functional Requirements
1. FR-01: Giữ nguyên hình icon cũ; nét có màu, bên trong tô cùng màu nhưng mờ, đặt trên ô nền bo tròn cùng màu nhạt. Đầu mỗi nhóm kỹ năng có nền nhạt cùng màu.
2. FR-02: Áp dụng cho icon từng dạng bài, icon đầu mỗi kỹ năng trong danh sách luyện tập và bốn thẻ ở mục "4 kỹ năng".
3. FR-03: Nói xanh dương, Viết xanh lá, Đọc tím, Nghe cam, tông tươi, có bộ màu riêng cho dark mode. Không phát sáng.
4. FR-04: Không đổi màu nền của web.

## Non-Functional Requirements
- Performance: SVG và CSS tĩnh, không thêm thư viện, ảnh, animation hay request.
- Accessibility: icon chỉ để trang trí, luôn đi kèm tên dạng bài.

## Success Criteria
- [ ] 22 dạng bài và 4 kỹ năng đều có màu ở cả light và dark mode.

## Out of Scope
- Icon ở thanh bên, ô tìm kiếm, trang Tổng quan và vòng tiến độ.
- Dark mode nền đen tuyền.
