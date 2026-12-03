# Sinh đề AI: một store phát lại cho cả trang

**Trạng thái:** Đang làm · **Tác giả:** quang · **Ngày:** 2026-12-03
**Tiếp nối:** [quang-ai-generation-replay-engine](../quang-ai-generation-replay-engine/plan.md) (lõi phát lại của một câu)
**Phạm vi:** chỉ `pte-web/apps/vendor-web` (`features/questiongeneration`, `features/batchgeneration`). Không đổi backend,
API hay định dạng SSE.
**Chuẩn bắt buộc:** `pte-web/docs/CODING_STANDARDS_WEB.md`, `pte-web/AGENTS.md`

## Vấn đề

Lõi phát lại (`buildScript`, `mergeSnapshot`, `advance`, `frameOf`) là hàm thuần và đúng cho một câu. Lớp điều phối
xung quanh thì được dựng cho "một câu đang mở tự giữ đồng hồ và đầu phát", rồi gắn thêm nhiều luồng, nhiều câu, chạy
nền, dừng sau mỗi bước. Trạng thái phát lại hiện nằm ở 6 chỗ, đồng bộ với nhau qua việc component mount/unmount:

| Nơi giữ | Nội dung |
|---|---|
| `hooks/useReplay.ts` | đồng hồ + đầu phát của câu đang mở, cờ dừng sau mỗi bước |
| `components/LaneReplay.tsx`, `hooks/useBackgroundReplay.ts` | đồng hồ nền cho luồng khác và câu khác |
| `replay/playheadStore.ts`, `utils/liveJobCache.ts` | biến toàn cục: đầu phát, dữ liệu stream |
| `hooks/useLiveJob.ts` | stream của một job, mở/đóng theo component |
| `batchgeneration/hooks/useBatchFocus.ts` | `seen`, `watchedLive`, `played`, `replaying` |
| `batchgeneration/components/_BatchDetailContent.tsx` | `laneStates` |

Lỗi gặp ngày 2026-12-03, tất cả cùng một gốc (trạng thái lệch giữa các nơi trên):

1. Tắt "Dừng sau mỗi bước" khi chuyển câu.
2. Báo "Đã xong bước: Kiểm tra" khi mới xong một lượt kiểm tra.
3. Thanh tiến trình chạy dở / về 0 khi đang dừng hoặc ở bước media của câu không có media.
4. Con trỏ AI và "Đang chấm" vẫn chạy khi đang dừng.
5. Màn hình nhấp nháy, trống rồi đầy lại khi chuyển câu.
6. Luồng không mở không chạy; câu không mở trong luồng đang mở bắt đầu lại từ đầu khi bấm vào.
7. Danh sách luồng có thể dài hơn số luồng server chạy song song.

## Mục tiêu

- **Một store** giữ mọi trạng thái phát lại của trang; **một đồng hồ** đẩy mọi câu đang theo dõi.
- Component chỉ đọc và vẽ. Mount, unmount, chuyển câu, chuyển luồng không đổi gì trong phát lại.
- Mọi thứ hiển thị (khung hình, thanh tiến trình, giai đoạn luồng, "Chờ Tiếp tục", danh sách luồng) là hàm thuần của
  store.
- Bộ test kịch bản cấp lô chạy mọi lỗi ở trên như kịch bản cố định, kiểm bất biến ở mọi tick, trước khi giao.

## Quyết định thiết kế

1. **Store ngoài React** (`replay/store/`): trạng thái là một object bất biến; thay đổi chỉ qua các hàm thuần
   `applyEvent`, `applyRecords`, `tick`, `release`, `setSettings`, `focus`. React đọc bằng `useSyncExternalStore` với
   selector, nên câu không đổi thì component không render lại.
2. **Một đồng hồ** (`requestAnimationFrame`, giới hạn 250 ms mỗi khung) gọi `tick` cho mọi câu của mọi job đang theo dõi.
   Câu đang mở và câu chạy nền đi cùng một hàm, cùng tốc độ, cùng luật dừng.
3. **Stream do store quản lý**: một `StreamManager` mở/đóng kết nối theo tập job cần theo dõi, kể cả kết nối lại và chế độ
   đọc một lần cho job đã xong (chuyển nguyên logic từ `useLiveJob`). Bản ghi job (polling) vẫn qua TanStack Query, chỉ
   đẩy vào store.
4. **Khe phát lại** bằng cài đặt "Luồng song song mỗi lô" (`maxConcurrentJobsPerBatch` của API trạng thái AI, thêm
   ở [quang-generation-fair-concurrency](../quang-generation-fair-concurrency/plan.md)). Backend dùng đúng giá trị này
   để giới hạn số job của lô chạy cùng lúc. Job vào khe theo thứ tự trong lô; phát lại xong thì rời khe, job kế tiếp vào. Danh sách luồng
   luôn ≤ số khe.
5. **Dừng sau mỗi bước** là cài đặt của trang (lưu trình duyệt), áp cho mọi câu; mỗi câu dừng ở cuối giai đoạn của nó;
   "Tiếp tục" thả câu đang mở.
6. **Giữ nguyên lõi**: `buildScript`, `mergeSnapshot`, `advance`, `frameOf`, `stepsOf`, `endsStage` không đổi hành vi
   (đã có test và harness).
7. **Trang một job** (`/admin/questions/ai-generation/[jobId]`, `LiveGenerationView`) dùng cùng store với một job.

## Các phase

| # | Phase | Trạng thái |
|---|---|---|
| 1 | [Store thuần: trạng thái, tick, sự kiện, selector](phase-01-store-core.md) | ✅ |
| 2 | [Bộ test kịch bản cấp lô (7 lỗi thành kịch bản)](phase-02-batch-scenarios.md) | ✅ |
| 3 | [Runtime: đồng hồ, StreamManager, khe phát lại](phase-03-runtime.md) | ✅ |
| 4 | [Nối giao diện, xóa đường cũ](phase-04-wire-ui.md) | 🟡 chờ người dùng kiểm tra |
| 5 | [Trang một job, kiểm thử tổng, báo cáo](phase-05-single-job-verify.md) | 🟡 trang một job đã nối (cùng phase 4) |

Phase 2 viết trước khi nối giao diện: kịch bản phải đỏ với bản cũ ở chỗ cần đỏ và xanh với store mới.

## Ngoài phạm vi

- Đổi backend: số luồng đã có sẵn qua `maxConcurrentJobs` (quyết định 4).
- Kiểm thử bằng trình duyệt tự động (người dùng tự kiểm tra cuối mỗi phase).
