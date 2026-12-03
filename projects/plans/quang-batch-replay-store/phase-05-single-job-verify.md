# Phase 5: trang một job, kiểm thử tổng, báo cáo

Repo: pte-web (vendor-web), pte-doc · Phụ thuộc: phase 4 · Trạng thái: ⬜

## Mục tiêu

Trang một job (`/admin/questions/ai-generation/[jobId]`, `LiveGenerationView`, hộp thoại sinh đề) dùng cùng store; kiểm
thử toàn bộ và báo cáo.

## Thay đổi

- `LiveGenerationView` và route một job bọc Provider của store với một job, một khe.
- Kịch bản một job (đã có trong harness) chạy qua store.
- Báo cáo `pte-doc/plans/reports/YYMMDD-batch-replay-store-verification.md`: kịch bản, bất biến, kết quả test, giới hạn.

## Test

- `tsc`, `eslint`, `vitest` toàn bộ vendor-web; harness một câu và kịch bản lô.
- Người dùng kiểm tra: trang một job, trang lô đang chạy, lô đã xong, lô tạm dừng rồi chạy lại.

## Trạng thái chất lượng

- [ ] Trang một job dùng store
- [ ] Test tổng xanh
- [ ] Báo cáo
- [ ] Người dùng kiểm tra
