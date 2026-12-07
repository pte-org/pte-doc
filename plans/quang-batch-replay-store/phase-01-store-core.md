# Phase 1: store thuần

Repo: pte-web (vendor-web `features/questiongeneration/replay/store/`) · Phụ thuộc: — · Trạng thái: ✅

## Mục tiêu

Mọi trạng thái phát lại của trang nằm trong một object, đổi chỉ qua hàm thuần, không phụ thuộc React hay thời gian
thật. Phase này chưa nối giao diện.

## Thay đổi

- **`ReplayState`**:
  - `jobs: Record<jobId, JobReplay>`: `script` (từ `buildScript`/`extendScript`), `items` (`LiveItems`), `record`
    (bản ghi job mới nhất), `connection`.
  - `playheads: Record<"jobId:index", Playhead>`.
  - `settings`: `charsPerSecond`, `pauseEachStep`.
  - `focus`: `{ jobId, index } | null` (chỉ để selector biết câu đang mở; không ảnh hưởng `tick`).
  - `slots`: số khe, danh sách job đang chiếm khe theo thứ tự.
- **Hàm thuần**:
  - `applyEvent(state, jobId, event)`: dùng `extendScript` và `applyLiveEvent` hiện có.
  - `applyRecords(state, job)`: kết quả câu (dùng `settleOutcome`, `reasonFor` như `useLiveJob`).
  - `tick(state, elapsedMs)`: `advance` cho mọi câu của mọi job đang trong khe.
  - `release(state, jobId, index)`: `nextReleased`.
  - `setSettings`, `setFocus`, `follow(state, jobIds)`, `admit(state)` (vào/rời khe).
- **Selector**: `frameOfQuestion(state, jobId, index, context)`, `laneOf(state, jobId)` (giai đoạn, dừng, xong),
  `lanes(state)`, `isReplaying(state, jobId)`, `openIndexOf(state, jobId)` (câu mở mặc định = câu đầu chưa phát xong).

## Ràng buộc

- Không biến toàn cục; `playheadStore.ts` và `liveJobCache.ts` bị thay ở phase 4.
- File ≤ 300 dòng, hàm có kiểu trả về; không `any`.

## Test

- Mỗi hàm thuần: trường hợp thường, biên (job không có câu, snapshot lặp, kết nối lại).
- `tick` không bao giờ lùi đầu phát; `focus` không đổi kết quả `tick`.

## Trạng thái chất lượng

- [x] Kiểu `ReplayState` và hàm thuần (`store/`: storeTypes, initialState, jobAccess, jobs, progress, slots, playback,
  selectors; `replay/playhead.ts` giữ `playheadKey`/`samePlayhead`)
- [x] Selector (`frameOfQuestion`, `laneOf`, `lanesOf`, `isReplaying`, `isPlaying`, `openIndexOf`)
- [x] Unit test xanh: `tests/.../replay/store/store.test.ts` 12/12. Test bắt được một lỗi thật: job đổi từ chờ sang chạy
  không được chia khe lại; nay mọi thay đổi job đều chia khe lại.
