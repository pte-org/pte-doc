# Phase 2: vendor-web, trang cấu hình AI

Repo: pte-web (vendor-web `features/aiadmin`, `packages/api-client`) · Phụ thuộc: phase 1 · Trạng thái: 🟡 (chờ người dùng kiểm tra)

## Thay đổi

- `api-client` `types/ai`: bỏ `maxItemsPerJob`, thêm `maxConcurrentJobsPerBatch`.
- `GENERATION_LIMITS`: bỏ ô "Mỗi lần tạo"; thêm ô `maxConcurrentJobsPerBatch` ngay sau ô toàn hệ thống.
- Nhãn (vi/en): `MAX_JOBS` → "Luồng song song toàn hệ thống" / "Platform concurrency"; `MAX_JOBS_PER_BATCH` →
  "Luồng song song mỗi lô" / "Concurrency per batch"; đơn vị "{count} luồng" / "{count} lanes". Xoá `MAX_PER_JOB`.
- Gợi ý: thêm chữ cho `MAX_JOBS_HINT` (đang được tham chiếu nhưng chưa có chữ) và `MAX_JOBS_PER_BATCH_HINT`.
- Kiểm tra form: mỗi lô ≤ toàn hệ thống.

## Test

- Unit test luật trần (`aboveCeiling`, dùng chung cho cặp ngày và cặp luồng): vượt trần bị chặn, bằng được, cặp cũ
  không ai sửa không chặn.
- `tsc`, `eslint`, `vitest` vendor-web. Người dùng kiểm tra trang cấu hình AI.

## Trạng thái chất lượng

- [x] Kiểu + ô
- [x] Nhãn, gợi ý (gợi ý hiện dưới dải giới hạn khi chỉnh, như hai gợi ý cũ)
- [x] Test xanh: tsc vendor-web + api-client, eslint aiadmin, vitest aiadmin 89/89
- [ ] Người dùng kiểm tra
