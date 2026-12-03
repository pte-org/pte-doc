# Phase 4: nối giao diện, xóa đường cũ

Repo: pte-web (vendor-web) · Phụ thuộc: phase 2, 3 · Trạng thái: 🟡 chờ người dùng kiểm tra

## Mục tiêu

Trang lô chỉ đọc từ store. Xóa mọi nơi giữ trạng thái phát lại riêng.

## Thay đổi

- **Đọc từ store**: `_ReplayItemPanel` (frame, Tiếp tục, cài đặt), `_LiveJobItemList` (câu mở, nhãn giai đoạn từng câu),
  `LiveJobPanel` (job, kết nối), `_BatchSidebar` (luồng, giai đoạn, "Chờ Tiếp tục"), `_BatchDetailContent`,
  `_BatchJobPicker`, `_BatchFocusNav`.
- **`useBatchFocus`**: chỉ giữ job/câu người dùng chọn; `seen` giữ cho đánh dấu "chưa xem". `watchedLive`, `played`,
  `replaying` thay bằng selector của store.
- **Xóa**: `hooks/useReplay.ts`, `hooks/useBackgroundReplay.ts`, `components/LaneReplay.tsx`,
  `replay/playheadStore.ts`, `utils/liveJobCache.ts`, `laneStates`; `hooks/useLiveJob.ts` thành phần của
  `StreamManager` hoặc bị xóa.
- `key={focused.jobPublicId}` trên `LiveJobPanel` giữ hay bỏ đều không ảnh hưởng phát lại (kiểm bằng test).

## Ràng buộc

- Giữ nguyên hành vi đã duyệt: tốc độ gõ, Dừng sau mỗi bước, Tiếp tục, Hiện hết, câu trước/câu tiếp, lưới kết quả.
- Component ≤ 150 dòng, file ≤ 300 dòng; chữ trong messages/constants.

## Test

- Kịch bản phase 2 xanh; test component hiện có xanh (sửa theo API mới, giữ khẳng định).
- `tsc`, `eslint`, `vitest` toàn bộ vendor-web.
- Người dùng kiểm tra trang lô thật (3 luồng, có luồng nhiều câu, bật dừng sau mỗi bước).

## Trạng thái chất lượng

- [x] Giao diện đọc từ store: `_ReplayItemPanel` (frame, Tiếp tục, dừng sau mỗi bước, tốc độ), `_LiveJobItemList` (câu
  mở mặc định = câu đầu chưa phát xong, nhãn mọi hàng theo phát lại, báo store câu đang mở), `LiveJobPanel`
  (`useStoreJob`), trang lô (`BatchDetailView` bọc `ReplayStoreProvider` với số khe = "Luồng song song mỗi lô";
  `_BatchDetailContent` theo dõi các job đã thấy chạy, `JobFeed` cho mỗi job, luồng = khe của store,
  `batchAsWatched` cho job chờ khe hiện "chờ").
- [x] Đường cũ đã xóa: `useLiveJob` (thay bằng `useJobFeed`/`useStoreJob`; kết nối do StreamManager), `useReplay`,
  `useBackgroundReplay`, `LaneReplay`, `playheadStore`, `laneState`, `liveJobCache`, hook `usePauseEachStep` (giữ
  đọc/ghi localStorage), `played`/`markPlayed`/`replayDone`/`replaying` trong `useBatchFocus`, `replayingJobs`.
- [x] Test xanh: tsc, eslint (0 lỗi; 6 cảnh báo có sẵn ở file khác), vitest toàn vendor-web 1106/1106.
- [ ] Người dùng kiểm tra
