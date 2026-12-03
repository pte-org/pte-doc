# Phase 2: bộ test kịch bản cấp lô

Repo: pte-web (vendor-web `tests/unit/features/questiongeneration/replay/`) · Phụ thuộc: phase 1 · Trạng thái: ✅

## Mục tiêu

Chạy cả trang lô trong bộ nhớ với đồng hồ giả: sự kiện server của nhiều job theo thời gian, cộng thao tác người dùng
(chuyển luồng, chuyển câu, bật/tắt dừng, Tiếp tục, đổi tốc độ, mất kết nối). Kiểm bất biến ở mọi tick.

## Thay đổi

- **`runBatch(scenario)`**: dựng từ harness một câu hiện có (`runReplay.ts`, `invariants.ts`), mở rộng cho nhiều job và
  thao tác người dùng theo mốc thời gian.
- **Bất biến cấp lô** (thêm vào I1–I6 hiện có):
  - B1 đầu phát của mọi câu không lùi; chuyển câu/luồng không đổi đầu phát.
  - B2 thanh tiến trình của mọi câu không lùi và không có ô nào "đang chạy" khi câu đang dừng.
  - B3 chỉ dừng ở cuối giai đoạn; nhãn "Đã xong bước" khớp giai đoạn vừa xong.
  - B4 đang dừng thì không có phần nào "đang làm" (con trỏ, "Đang chấm").
  - B5 câu đã phát xong không phát lại; câu không mở vẫn chạy.
  - B6 số luồng hiện ≤ số khe; job rời khe chỉ khi phát lại xong.
  - B7 dữ liệu một job không bao giờ rỗng lại sau khi đã có (kể cả khi kết nối lại).
- **Kịch bản cố định** cho 7 lỗi trong plan, mỗi lỗi một kịch bản đặt tên theo lỗi, thêm: 3 luồng × 2 câu; server nhanh
  hơn phát lại; job xong trước khi vào khe; lô tạm dừng rồi chạy lại.

## Ràng buộc

- Không dùng thời gian thật hay DOM; chạy dưới 5 giây cho toàn bộ kịch bản.

## Test

- Kịch bản chạy trên store phase 1 phải xanh. Lỗi thêm về sau: thêm kịch bản trước, rồi mới sửa.

## Trạng thái chất lượng

- [x] `runBatch` và bất biến B1–B7 (`tests/.../replay/batch/`: serverJobs, batchInvariants, runBatch)
- [x] 7 kịch bản lỗi + 5 kịch bản lô (thêm: mất kết nối rồi nối lại)
- [x] Xanh trên store, chạy ~1 s. Kiểm ngược bằng lỗi cố ý: chỉ câu đang mở chạy (11 đỏ), mở câu tắt "dừng sau mỗi
  bước" (2 đỏ), khe vượt sức chứa (3 đỏ), Tiếp tục phát lại từ đầu (2 đỏ), job server xong không được vào khe (3 đỏ).
