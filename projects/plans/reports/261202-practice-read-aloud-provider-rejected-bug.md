# Bug: Mất kết nối mạng trong lúc AI chấm khiến câu luyện tập bị khóa vĩnh viễn ("không thể chấm lại nữa")

**Bug:** Trong phần luyện tập (Practices), nếu server mất kết nối mạng trong lúc đang gọi AI chấm một câu nói (đã tái hiện với Read Aloud), sau khi có mạng lại câu đó chuyển sang lỗi và màn hình hiện "Chúng tôi không thể chấm câu trả lời này" kèm "Câu trả lời này không thể chấm lại nữa". Học viên mất luôn lượt chấm của câu đó dù bài làm và file ghi âm đã lưu đầy đủ, và lỗi không do họ gây ra. Một lỗi mạng tạm thời lẽ ra phải cho bấm "Chấm lại".

**Step:**
1. Chạy hệ thống ở local (backend gọi AI gateway Capstone qua internet).
2. Học viên làm một câu Read Aloud, ghi âm và nộp.
3. Bấm "Chấm điểm" bằng AI.
4. Trong lúc đang chấm, ngắt wifi, sau đó kết nối lại.
5. Câu chuyển sang lỗi, màn hình hiện "Câu trả lời này không thể chấm lại nữa", không có nút "Chấm lại".

**Log đã ghi nhận (phiên 97, câu 1, ngày 02/12/2026, giờ UTC):**

```
14:05:50  gửi job chấm
14:06:35  ProviderGuard: OpenAI-compatible Capstone PROVIDER_NETWORK_ERROR on attempt 1; retrying in 2000 ms
14:07:01  PracticeAiScoringService: Practice AI scoring failed for task READ_ALOUD: PROVIDER_RESPONSE_INVALID
14:07:01  PracticeScoringWorker: Practice scoring for item 14787757-... failed: PROVIDER_REJECTED
```

DB (`practice_responses`): `scoring_status = FAILED`, `scoring_failure_code = PROVIDER_REJECTED`, `scoring_attempts = 1`.

**Nguyên nhân (theo log và code):**
1. Lần gọi AI đầu tiên bị đứt mạng. Server phân loại đúng là `PROVIDER_NETWORK_ERROR` và tự thử lại sau 2 giây (`ProviderGuard`).
2. Lần thử lại, sau khi có mạng, nhận được phản hồi HTTP 2xx nhưng nội dung không đọc được thành kết quả chấm, nên bị đánh `PROVIDER_RESPONSE_INVALID`. Có ba chỗ có thể ném lỗi này: thân phản hồi không phải JSON (`VendorHttp.readJson`), JSON không có `choices` (`OpenAiCompatibleStructuredClient.parse`), hoặc JSON sai khuôn điểm sau 3 lần gọi (`TraitScoreCollector`). Log hiện tại không cho biết là chỗ nào, vì code cố ý bỏ nội dung phản hồi khỏi lỗi và chỉ ghi tên lý do.
3. `PracticeFailureMapping` gộp `PROVIDER_RESPONSE_INVALID` vào `PROVIDER_REJECTED`, và mã này được đặt là không cho chấm lại (`PracticeScoringFailure.PROVIDER_REJECTED(false)`). Kết quả là giao diện khóa luôn việc thử lại.

Như vậy, một sự cố mạng tạm thời đi qua bước thử lại rồi biến thành lỗi "vĩnh viễn".

**Các lần lỗi cùng dấu hiệu trước đó** (cùng mã `PROVIDER_REJECTED`, chạy khoảng 39–44 giây rồi mới lỗi):

| Phiên | Câu | Mã lỗi | Số lần chấm |
|---|---|---|---|
| 95 | 3, 5 | `PROVIDER_REJECTED` | 1 |
| 92 | 2 | `PROVIDER_REJECTED` | 1 |
| 86 | 1 | `PROVIDER_REJECTED` | 3 |

Chưa có log cho các lần này, nên chưa khẳng định chúng cùng do mất mạng.

**Đề xuất:**
1. Cho phép chấm lại với lỗi `PROVIDER_RESPONSE_INVALID`. Tách nó khỏi `PROVIDER_REJECTED` thành một lỗi riêng có thể thử lại, vẫn giữ giới hạn `practice_scoring_max_retries` (hiện là 2). Các lý do thật sự không thể thử lại (nội dung bị chặn, khóa sai) vẫn khóa như cũ.
2. Ghi rõ chỗ ném lỗi và mô tả ngắn, không chứa nội dung bài làm: mã HTTP, phản hồi rỗng hay không phải JSON, thiếu `choices`, hay tên trường sai khuôn. Lưu vào log và vào DB thay cho mã gộp.
3. Khi một lần gọi vừa gặp lỗi mạng, xem phản hồi sai định dạng ở lần thử lại ngay sau đó là lỗi tạm thời và cho thử lại.
4. Cho phép chấm lại lỗi `INTERNAL` (job hỏng hẳn ở hàng chờ), vì hiện học viên bị kẹt dù không phải lỗi của họ.
5. Đặt lại các câu đã bị khóa vì lỗi này (phiên 86, 92, 95, 97) về trạng thái chưa chấm sau khi sửa.

**Ghi chú liên quan (bug khác, phát hiện khi đọc log):**
- Từ khi dựng lại server, log liên tục có `UnexpectedRollbackException: Transaction silently rolled back because it has been marked as rollback-only`. Mỗi lần đều đi ngay sau cảnh báo `Chat daily limit could not be read (PlatformSettingNotFoundException)`, cùng thời điểm đến mili giây. Nghĩa là cài đặt giới hạn chat hằng ngày không có trong DB local, lỗi đọc bị bắt bên trong một transaction nhưng transaction đã bị đánh dấu rollback, nên request đó trả lỗi 500. Cần theo dõi riêng.
- Bug "bản ghi chữ trống nhưng AI vẫn cho nhận xét" khiến câu bị chấm 0 điểm và mọi từ bị đánh "Left out" (`noSpeech = heard.transcript().isBlank()` trong `ModelAudioScorer`). Cần theo dõi riêng.
