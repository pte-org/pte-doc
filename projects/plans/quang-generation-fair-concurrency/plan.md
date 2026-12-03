# Sinh đề AI: luồng song song toàn hệ thống và mỗi lô, lô tự chia theo luồng

**Trạng thái:** Đang làm · **Tác giả:** quang · **Ngày:** 2026-12-03
**Liên quan:** [quang-batch-replay-store](../quang-batch-replay-store/plan.md) (số khe phát lại = luồng mỗi lô)
**Phạm vi:** `pte-api` (billing `QuestionGenerationLimit`, itembank generation), `pte-web/apps/vendor-web` (aiadmin)
**Chuẩn bắt buộc:** `docs/CODING_STANDARDS_API.md`, `docs/CODING_STANDARDS_WEB.md`

## Vấn đề

1. Chỉ có một cài đặt **"Chạy đồng thời"** (`question_generation_max_concurrent_jobs`, mặc định 3), vừa giới hạn toàn
   hệ thống (`JobLeaseService.claimNext`), vừa giới hạn số job của một lô (`QuestionGenerationBatchService`,
   `BatchChainingService.topUp`). Job được nhận theo `created_at`, nên lô tạo trước chiếm hết luồng: 3 admin cùng sinh
   đề thì người thứ hai, thứ ba chờ lô đầu gần xong.
2. **"Mỗi lần tạo"** (`question_generation_max_items_per_job`, 10) là kích thước cắt nội bộ của lô, không phải giới hạn
   nghiệp vụ: hộp thoại sinh đề dùng chung cho sinh lẻ (đúng 1 câu) và lô, nên con số này không chặn người dùng nhưng
   gây hiểu nhầm. Nó còn làm lô nhỏ chạy ít luồng (10 câu cùng dạng = 1 job = 1 luồng). Form cho nhập 1–50 trong khi
   server chỉ nhận 1–10.

## Mục tiêu

- Hai cài đặt luồng, tên rõ nghĩa:

  | Key | Nhãn (vi / en) | Mặc định | Khoảng | Gợi ý dưới ô |
  |---|---|---|---|---|
  | `question_generation_max_concurrent_jobs` (giữ key) | **Luồng song song toàn hệ thống** / Platform concurrency | giữ giá trị đang lưu (3) | 1–20 | Tổng số tác vụ sinh đề chạy cùng lúc trên cả hệ thống. Đặt theo giới hạn tốc độ của nhà cung cấp AI. |
  | `question_generation_max_concurrent_jobs_per_batch` (mới) | **Luồng song song mỗi lô** / Concurrency per batch | 3 | 1–20, ≤ toàn hệ thống | Số tác vụ của một lô chạy cùng lúc. Khi nhiều lô cùng chạy, luồng trống được chia đều cho các lô. |

- **Bỏ "Mỗi lần tạo"**: lô tự chia mỗi dòng (mỗi nhóm chủ đề) thành `min(số câu, luồng mỗi lô)` phần đều nhau.
  60 câu, 3 luồng → 20/20/20; 10 câu → 4/3/3; 2 câu → 1/1. Sinh lẻ giữ tối đa 10 câu (hằng số, như API hiện nay).
- **Chia đều**: luồng trống giao cho lô đang chạy ít job nhất; bằng nhau thì lô tạo trước. Job lẻ, job xem trước vẫn ưu
  tiên như hiện nay.

## Quyết định thiết kế

1. Giữ key toàn hệ thống: không đổi dữ liệu, không đổi biến môi trường; chỉ đổi nhãn, mô tả.
2. Key mỗi lô mới, migration `V72` seed 3 (setting mới phải seed; đọc setting thiếu làm transaction rollback-only).
3. `V72` cũng: xoá setting `question_generation_max_items_per_job`; nới CHECK `requested_count` thành 1–500 (trần một
   lô, `MAX_ITEMS_PER_BATCH_HARD_LIMIT`).
4. Mỗi lô dùng giá trị mới ở chỗ chia, chỗ tạo lô (job `QUEUED` ban đầu) và `topUp`. Toàn hệ thống chỉ dùng ở
   `claimNext`.
5. Chia đều bằng thứ tự trong `findNextQueued`; không thêm bảng hay cột.
6. Mỗi lô ≤ toàn hệ thống: kiểm ở server khi lưu (theo mẫu `GenerationDailyLimitRule`) và ở form.
7. API trạng thái AI: bỏ `maxItemsPerJob`, thêm `maxConcurrentJobsPerBatch`.
8. Thread pool worker vẫn theo `CONCURRENT_JOBS.maximum()` (20).

## Các phase

| # | Phase | Trạng thái |
|---|---|---|
| 1 | [Backend: cài đặt mỗi lô, tự chia, chia đều, V72](phase-01-backend.md) | 🟡 |
| 2 | [vendor-web: bỏ "Mỗi lần tạo", hai ô luồng, nhãn, gợi ý](phase-02-settings-ui.md) | 🟡 |

## Lưu ý vận hành

- Sau khi triển khai, toàn hệ thống vẫn là 3 = mỗi lô 3, nên chỉ một lô chạy 3 luồng cùng lúc như trước. Muốn nhiều
  admin chạy song song thì nâng "Luồng song song toàn hệ thống" theo rate limit của key AI.
- Lô đang mở lúc triển khai giữ cách chia cũ (job đã tạo); chỉ lô mới chia theo luồng.

## Ngoài phạm vi

- Tự điều chỉnh số luồng theo lỗi 429 của nhà cung cấp.
- Chạy nhiều instance `app`.
