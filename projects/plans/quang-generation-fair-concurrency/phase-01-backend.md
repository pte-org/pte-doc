# Phase 1: backend

Repo: pte-api · Phụ thuộc: — · Trạng thái: ✅ (chờ người dùng kiểm tra)

## Thay đổi

- `billing/QuestionGenerationLimit`: bỏ `ITEMS_PER_JOB`; thêm `CONCURRENT_JOBS_PER_BATCH`
  (`question_generation_max_concurrent_jobs_per_batch`, 3, 1–20); mô tả `CONCURRENT_JOBS` = tổng toàn hệ thống.
- `GenerationLimits`: bỏ `maxItemsPerJob()`, thêm `maxConcurrentJobsPerBatch()`; `QuestionGenerationProperties`
  bỏ `maxItemsPerJob`, thêm `maxConcurrentJobsPerBatch` (env `QUESTION_GEN_MAX_CONCURRENT_JOBS_PER_BATCH`);
  `application.yml`, `.env.example`, `docker-compose.services.yml` theo.
- `BatchSplitter.split(rows, lanes)`: mỗi nhóm chủ đề chia thành `min(count, lanes)` phần đều nhau.
- `QuestionGenerationBatchService.create`, `BatchChainingService.topUp`: dùng luồng mỗi lô.
- `QuestionGenerationJobService`: sinh lẻ kiểm theo `MAX_ITEMS_PER_JOB_HARD_LIMIT` (10), không đọc setting.
- `GenerationJobRepository.findNextQueued`: `(batch_id is not null)`, số job có lease của cùng lô (tăng dần),
  `created_at`, `batch_seq`, `id`.
- Lưu cài đặt: `GenerationConcurrencyRule` (mỗi lô ≤ toàn hệ thống), mã lỗi trong `BillingConstants`.
- `AiStatusResponse.Limits` + `AiOverviewService`: bỏ `maxItemsPerJob`, thêm `maxConcurrentJobsPerBatch`.
- `V77__question_generation_concurrency_per_batch.sql`: seed key mới, xoá key "mỗi lần tạo", nới CHECK
  `requested_count` 1–500. Áp tay vào DB local (local-schema).

## Test

- `BatchSplitter`: 60/3 → 20/20/20; 10/3 → 4/3/3; 2/3 → 1/1; chủ đề; seq liên tục.
- Rule: mỗi lô > toàn hệ thống bị từ chối; bằng được; chỉ kiểm khi lưu một trong hai.
- `findNextQueued` (Postgres IT nếu có DB test): lô ít job chạy được trước; bằng nhau theo lô tạo trước; job lẻ trước.
- Compile, test module liên quan, full suite; báo các lỗi có sẵn. Rebuild container `app` local.

## Trạng thái chất lượng

- [x] Cài đặt + V77 (đã áp tay vào DB local)
- [x] Tự chia + chia đều
- [x] Rule
- [x] Test: 201 test liên quan xanh; full suite 6078 test, 6 lỗi đều có sẵn (`EXPIRING_SOON_DAYS` ×4,
  `SourceFileSizeTest` ở `BrandedEmailTemplate`/`ExamPublishService`, `ModuleStructureTest` proctoring→session).
  Postgres IT bỏ qua (không có DB test riêng). Container `app` đã rebuild, healthy.
