# Phase 3: runtime (đồng hồ, stream, khe)

Repo: pte-web (vendor-web `features/questiongeneration/replay/store/`) · Phụ thuộc: phase 1; phase 1 của quang-generation-fair-concurrency (field `maxConcurrentJobsPerBatch`) · Trạng thái: ✅

## Mục tiêu

Phần có tác dụng phụ quanh store thuần: một đồng hồ, kết nối stream theo tập job cần theo dõi, cầu nối React.

## Thay đổi

- **`createReplayStore()`**: giữ `ReplayState`, `subscribe`/`getSnapshot` cho `useSyncExternalStore`, `dispatch` gọi hàm
  thuần phase 1. Một instance cho mỗi trang (Provider), không phải biến toàn cục của module.
- **Đồng hồ**: một `requestAnimationFrame`, giới hạn 250 ms; dừng khi không còn câu nào chạy (không đốt CPU khi mọi câu
  đều dừng hoặc xong).
- **`StreamManager`**: mở/đóng `followQuestionGenerationJob` theo `follow(jobIds)`; chuyển nguyên luật của `useLiveJob`:
  kết nối lại sau `LIVE_RECONNECT_DELAY_MS`, đọc một lần cho job đã xong, mở lại khi job chuyển giữa chờ và chạy (lô
  tạm dừng). Không mở hai kết nối cho cùng một job.
- **Khe**: số khe = `maxConcurrentJobsPerBatch` từ API trạng thái AI (cài đặt "Luồng song song mỗi lô"); job vào theo `batchSeq`.
- **Hook React mỏng**: `useReplayFrame(jobId, index, context)`, `useLane(jobId)`, `useLanes()`, `useReplaySettings()`,
  `useReplayActions()`.

## Ràng buộc

- Không còn `setInterval` hay đồng hồ ở component.
- Đóng trang thì đóng mọi kết nối.

## Test

- `StreamManager` với client giả: mở/đóng đúng tập, không trùng kết nối, kết nối lại, đọc một lần.
- Đồng hồ với `requestAnimationFrame` giả: dừng khi không có gì chạy.
- Kịch bản phase 2 chạy qua store runtime (đồng hồ giả) vẫn xanh.

## Trạng thái chất lượng

- [x] Store runtime + Provider (`replay/runtime/`, `components/ReplayStoreProvider.tsx`)
- [x] StreamManager (một kết nối mỗi job, theo store chứ không theo panel)
- [x] Khe (`setCapacity` từ Provider; trang lô truyền `maxConcurrentJobsPerBatch` ở phase 4)
- [x] Hook React (`hooks/useReplayStore.ts`: `useReplaySelector` có so sánh, `useReplayFrame`, `useReplayLanes`,
  `useJobReplay`, `useJobRecord`, `useReplayPace`; `hooks/useReplayActions.ts`)
- Test: `tests/.../replay/runtime/runtime.test.ts` 5/5 (đồng hồ dừng khi không có gì chạy và chạy lại khi store đổi;
  mở câu khác không đổi đầu phát; stream mở/đóng đúng tập, nối lại sau trễ, đọc một lần job đã xong, rời trang đóng hết).
  Kịch bản phase 2 chạy trên cùng hàm `tick` mà đồng hồ gọi.
