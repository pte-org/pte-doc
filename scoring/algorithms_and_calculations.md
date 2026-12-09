# Thuật toán và phép tính trong pte-api

Khảo sát ngày 2026-11-26, chỉ phạm vi `pte-api`. Hệ thống không có machine learning tự viết. Phần "thuật toán" gồm công thức tính điểm, vài thuật toán chọn và sắp xếp, xử lý audio, độ bền khi gọi AI, và mã hóa/băm.

Đường dẫn gốc: `pte-api/app/src/main/java/com/pte/` (viết tắt `…/`).

## 1. Chấm điểm và tính điểm

| Thuật toán                      | Nằm ở                                                                                                                         | Cách tính                                                                                                                                                                                                                                                      |
| ------------------------------- | ----------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Điểm kỹ năng 10–90**          | [AggregationCore](../pte-api/app/src/main/java/com/pte/reporting/internal/service/aggregation/AggregationCore.java)           | `10 + 80 × Σ(w × avg/100) / Σw`, làm tròn half-up. Task type chưa có điểm thì bị loại khỏi cả hai tổng (không tính là 0). Câu bỏ trống tính là 0. Overall chỉ tính khi đủ cả 4 kỹ năng.                                                                        |
| **Ước tính điểm mock test**     | [PracticeScoreEstimator](../pte-api/app/src/main/java/com/pte/practice/internal/service/mocktest/PracticeScoreEstimator.java) | Cùng công thức trên. Khác: câu bỏ qua tính 0, câu chấm lỗi bị loại và đếm riêng. Code được copy chứ không gọi chung, nên hai nơi phải sửa đồng bộ.                                                                                                             |
| **Trắc nghiệm một đáp án**      | `OptionAnswerScorer`                                                                                                          | Đúng 100, sai 0.                                                                                                                                                                                                                                               |
| **Trắc nghiệm nhiều đáp án**    | `OptionAnswerScorer`                                                                                                          | +1 mỗi lựa chọn đúng, −1 mỗi lựa chọn sai, tối thiểu 0, rồi quy ra %.                                                                                                                                                                                          |
| **Re-order paragraphs**         | `OptionAnswerScorer`                                                                                                          | Mỗi cặp đoạn đứng cạnh nhau đúng thứ tự được 1 điểm (điểm từng phần).                                                                                                                                                                                          |
| **Điền chỗ trống**              | `OptionAnswerScorer`, `ReferenceAnswerScorer`                                                                                 | Số ô đúng chia tổng số ô.                                                                                                                                                                                                                                      |
| **Highlight incorrect words**   | `ReferenceAnswerScorer`                                                                                                       | +1 mỗi từ đúng, −1 mỗi từ sai, tối thiểu 0.                                                                                                                                                                                                                    |
| **Write From Dictation**        | `ReferenceAnswerScorer`                                                                                                       | Dùng **LCS** (longest common subsequence) giữa câu chuẩn và câu trả lời. Không phân biệt hoa thường, bỏ dấu câu; từ đảo thứ tự hoặc lặp không được tính.                                                                                                       |
| **Quy đổi Azure sang band 0–5** | [AzureBandMapping](../pte-api/app/src/main/java/com/pte/scoring/internal/rubric/speech/AzureBandMapping.java)                 | Pronunciation lấy từ `accuracy`. Oral Fluency lấy trung bình `fluency` và `prosody`, hoặc chỉ `fluency` nếu Azure không trả prosody. So với bảng ngưỡng theo phiên bản. Ngưỡng là đề xuất của team, `calibrated = false` (chưa hiệu chuẩn với giám khảo thật). |
| **Median-of-3**                 | [MedianOfThreeScoring](../pte-api/app/src/main/java/com/pte/scoring/internal/rubric/prompt/MedianOfThreeScoring.java)         | Chấm AI 3 lần, lấy giá trị giữa của từng trait. **Chưa nối vào luồng chấm** (chưa đo được độ ổn định vì thiếu Gemini key).                                                                                                                                     |

## 2. Ra đề và chọn câu hỏi

- **[BalancedCountPlanner](../pte-api/app/src/main/java/com/pte/assessment/internal/service/assembly/BalancedCountPlanner.java) + `JointSearch`**: quyết định mỗi task type được bao nhiêu câu.
  - Duyệt mọi tổ hợp số câu sao cho thời gian từng phần nằm trong khung cho phép.
  - Bốc ngẫu nhiên có trọng số, ưu tiên tổ hợp gần giữa khung, tránh hai cực all-min/all-max.
  - Tổng thời gian tối đa chỉ là giới hạn mềm.
  - Số tổ hợp vượt 5 triệu thì không lập kế hoạch.
- **[StratifiedQuestionPicker](../pte-api/app/src/main/java/com/pte/assessment/internal/service/assembly/StratifiedQuestionPicker.java)**: chọn câu theo tỉ lệ CEFR.
  - Chia quota cho từng level bằng largest-remainder rounding.
  - Lấy câu từ level còn nhiều quota nhất; thiếu thì dùng level gần nhất.
- **[Seeds](../pte-api/app/src/main/java/com/pte/assessment/internal/service/assembly/Seeds.java)**: trộn seed bằng SplitMix64 để seed liền nhau vẫn cho đề khác hẳn. Cùng seed thì luôn ra cùng đề.
- **[ExamTimeModel](../pte-api/app/src/main/java/com/pte/assessment/internal/service/timing/ExamTimeModel.java)**: thời lượng dự kiến = `(prep + response + thời gian phát stimulus) × số câu`.
- **[SkillWeightNormalizer](../pte-api/app/src/main/java/com/pte/assessment/internal/service/definition/SkillWeightNormalizer.java)**: gợi ý chỉnh trọng số để mỗi cột kỹ năng đúng 100.
  - Hai cách chia: tỉ lệ theo trọng số cũ, hoặc chia đều phần thiếu.
  - Phần lẻ do làm tròn dồn vào trọng số lớn nhất.
- **`PracticeQuestionPicker`**: xáo trộn ngẫu nhiên, ưu tiên câu học viên chưa làm.
- **`VoicePicker`**: chọn giọng đọc, xen kẽ US/UK theo seed.

### Quy trình random ra một đề từ template

Code chính: [ExamBlueprintAssembler](../pte-api/app/src/main/java/com/pte/assessment/internal/service/ExamBlueprintAssembler.java).

1. **Bốc một con số ngẫu nhiên (seed).** Khi host xuất bản, hệ thống tạo một con số ngẫu nhiên mới và lưu lại cùng đề. Mọi bước sau dựa vào số này, nên dùng lại đúng số đó sẽ ra lại đúng đề cũ.
2. **Xem template cần những dạng câu nào.** Mỗi dạng (Read Aloud, MC single, Re-order...) có số câu tối thiểu và tối đa.
3. **Quyết định mỗi dạng lấy bao nhiêu câu.** Chọn ngẫu nhiên trong khoảng tối thiểu đến tối đa. Nếu template có khung thời gian thì chọn sao cho tổng thời gian mỗi phần nằm trong khung.
4. **Kiểm tra ngân hàng có đủ câu không.** Thiếu câu thì báo lỗi và không ra đề.
5. **Bốc câu cụ thể.** Với mỗi dạng, hệ thống xáo trộn các câu đã duyệt rồi lấy từ trên xuống cho đủ số câu. Câu nào cũng có cơ hội như nhau. Có hai điều chỉnh trước khi xáo:
   - Nếu template có tỉ lệ mức độ (CEFR), số câu được chia theo từng mức rồi bốc trong từng mức. Mức nào thiếu câu thì lấy mức gần nhất.
   - Nếu host bật "tránh câu lặp", các câu trung tâm đã dùng ở đề trước bị loại ra, miễn là phần còn lại vẫn đủ.
6. **Lưu đề** kèm seed và một báo cáo ghi lại cách chọn.

**Seed là gì?** Là con số dùng làm điểm bắt đầu cho việc random (nằm trong khoảng: từ −9.223.372.036.854.775.808 đến 9.223.372.036.854.775.807. Tức là khoảng từ −9,2 tỷ tỷ đến +9,2 tỷ tỷ, gồm khoảng 18,4 tỷ tỷ giá trị khác nhau). Cùng seed thì kết quả random giống hệt nhau, khác seed thì khác. Nhờ lưu seed nên có thể kiểm tra lại hoặc tạo lại đúng đề đã ra (miễn là ngân hàng câu và template chưa đổi).

**Seed được bốc như thế nào?** Hệ thống nhờ chính máy tính bốc số: khi host xuất bản, code gọi lệnh có sẵn của Java là `SecureRandom.nextLong()` ([ExamPublishService](../pte-api/app/src/main/java/com/pte/session/internal/service/draft/ExamPublishService.java)).

- Kết quả là một số nguyên rất lớn, ví dụ `-4821937502716483921`. Số này có khoảng 18 tỷ tỷ khả năng nên gần như không bao giờ trùng giữa hai lần.
- `SecureRandom` lấy "độ nhiễu" từ hệ điều hành (thời gian gõ phím, chuyển động chuột, biến động phần cứng) nên không ai đoán trước được số tiếp theo. Hệ thống cũng dùng loại random này để sinh license key và mật khẩu.
- Số này không phụ thuộc giờ, tên ca thi hay người bấm. Mỗi lần xuất bản đều bốc một số mới.
- Đây là nguồn ngẫu nhiên duy nhất của cả quá trình ra đề. Các bước sau chỉ biến con số này thành đề theo một công thức cố định.

**Bước nào dùng seed?** Chỉ có bước 3 và bước 5:

| Bước                          | Dùng seed?         | Vai trò                                                                        |
| ----------------------------- | ------------------ | ------------------------------------------------------------------------------ |
| 1. Bốc seed                   | Tạo ra seed        | Chỗ sinh số ngẫu nhiên.                                                        |
| 2. Đọc template               | Không              | Chỉ đọc cấu hình, giống nhau mọi lần.                                          |
| 3. Quyết định số câu mỗi dạng | **Có**             | Seed quyết định mỗi dạng lấy bao nhiêu câu, trong khoảng tối thiểu đến tối đa. |
| 4. Kiểm tra ngân hàng đủ câu  | Không              | Chỉ đếm câu có sẵn rồi so với số cần.                                          |
| 5. Bốc câu cụ thể             | **Có**             | Seed quyết định thứ tự xáo các câu, nên quyết định câu nào được chọn.          |
| 6. Lưu đề                     | Không dùng để tính | Chỉ ghi seed lại để sau này kiểm tra hoặc tạo lại đề.                          |

## 3. Xử lý audio và gọi AI

- **[AudioNormalizer](../pte-api/app/src/main/java/com/pte/scoring/internal/vendor/audio/AudioNormalizer.java)**: đưa audio về 16 kHz mono PCM bằng windowed-sinc resampling (low-pass 0.95 Nyquist). Giới hạn 180 giây.
- **[SilenceChunker](../pte-api/app/src/main/java/com/pte/scoring/internal/vendor/audio/SilenceChunker.java)**: cắt audio dài thành đoạn tối đa 28 giây cho Azure.
  - Đo RMS theo frame 20 ms, so với ngưỡng tương đối (percentile 10 và 90).
  - Điểm cắt nằm giữa khoảng lặng dài nhất trong khoảng 18–28 giây, hoặc ở frame yên nhất nếu không có khoảng lặng.
- **[ProviderGuard](../pte-api/app/src/main/java/com/pte/scoring/internal/vendor/ProviderGuard.java)**: retry và circuit breaker.
  - Retry tối đa 3 lần, backoff mũ từ 2 giây tới 10 giây, dừng khi hết `AiJobBudget`.
  - Breaker mở 60 giây sau 5 lần lỗi liên tiếp.

## 4. Báo cáo và thống kê

- **[TrendCalculator](../pte-api/app/src/main/java/com/pte/overview/internal/service/TrendCalculator.java)**: % thay đổi, làm tròn 1 chữ số thập phân. Kỳ trước bằng 0 thì trả `null`, không bịa số.
- **[SeatUtilisationRanking](../pte-api/app/src/main/java/com/pte/overview/internal/service/SeatUtilisationRanking.java)**: xếp hạng tenant theo tỉ lệ dùng chỗ. So sánh bằng nhân chéo số nguyên (không sai số), rồi xét số học viên và tên.
- **[MetricsCalculator](../pte-api/app/src/main/java/com/pte/itembank/internal/generation/pipeline/MetricsCalculator.java)**: độ khó văn bản sinh ra gồm số từ, độ dài câu trung bình và Flesch-Kincaid grade. Đếm âm tiết bằng heuristic (nhóm nguyên âm, xử lý "e" câm), chỉ là xấp xỉ.

## 5. Bảo mật và hạ tầng

- **Rate limit token bucket (Bucket4j trên Redis)**: [RateLimitFilter](../pte-api/app/src/main/java/com/pte/shared/web/RateLimitFilter.java) chặn theo user, tenant và IP. [LoginThrottle](../pte-api/app/src/main/java/com/pte/identity/internal/service/LoginThrottle.java) khóa sau 5 lần sai mật khẩu trong 15 phút, theo từng cặp tài khoản và IP.
- **Mã hóa bài nộp**: [SubmissionDecryptionService](../pte-api/app/src/main/java/com/pte/attempt/internal/service/SubmissionDecryptionService.java) dùng RSA-OAEP (SHA-256/MGF1) mở khóa AES, rồi giải mã bằng AES-GCM.
- **Băm SHA-256**:
  - `ScoreReviewVersion`: fingerprint phát hiện bản review đã cũ.
  - `ContentHasher`: băm nội dung câu hỏi.
  - `TokenHasher`: băm token.
  - `PracticeSessionRequestHashes`: băm request để chống gửi trùng.
  - Cloudinary: ký request.
- **Sinh mã bằng `SecureRandom`**: license key, mã ca thi dạng `FPT-261010-K7QM`, mật khẩu và username. Bảng chữ cái bỏ ký tự dễ nhầm (O, 0, I, 1).

## Điểm cần lưu ý

1. Chấm nói và viết phụ thuộc dịch vụ ngoài (Azure Speech, Gemini), không có model riêng.
2. Ngưỡng Azure sang band chưa hiệu chuẩn, nên điểm Pronunciation và Fluency chỉ là xấp xỉ.
3. Công thức điểm 10–90 có hai bản copy (reporting và practice). Code ghi chú phải sửa đồng bộ nhưng không có gì tự động kiểm tra.
4. Median-of-3 chưa được dùng.
5. `MetricsCalculator` có field `private int sentenceCount;` khai báo mà không dùng, có vẻ là sót lại.
6. Chưa khảo sát `pte-app` và `pte-web`, hai nơi này có thể có logic tính riêng (đồng hồ làm bài, cache offline).
