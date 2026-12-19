# Công thức chấm điểm

Tài liệu tóm tắt các công thức đang chạy trong `pte-api` (module `com.pte.scoring` và `com.pte.reporting`). Cơ chế và lý do thiết kế xem `AI_LOGIC.md`; chi tiết quy đổi Azure xem `reports/261110-pte-scoring-and-azure-band-mapping-report.md`.

Cập nhật 2026-12-15: mục 1.2 viết lại theo công thức điểm câu chỉnh được cho từng dạng bài, bỏ trọng số tiêu chí.

Điểm đi qua ba tầng:

```
Câu trả lời ──► Điểm từng tiêu chí ──► Điểm câu 0–100 ──► Trung bình theo dạng ──► Điểm kỹ năng / Overall 10–90
                 (AI, Azure, máy, giám khảo)   RubricScorer         AggregationCore          AggregationCore
```

1. **Điểm câu (raw)**, thang 0–100. Câu khách quan do bộ chấm đáp án tính; câu nói/viết chấm theo tiêu chí rồi gộp bằng `RubricScorer`.
2. **Trung bình theo dạng bài.**
3. **Điểm kỹ năng và điểm tổng**, thang 10–90, theo trọng số của template đề thi.

---

## 1. Điểm câu (0–100)

### 1.1 Câu có đáp án sẵn (`ObjectiveScoringService`)

| Dạng | Công thức |
|---|---|
| Chọn 1 đáp án (MC Reading/Listening single, Highlight Correct Summary, Select Missing Word) | Đúng = 100, sai = 0 |
| Chọn nhiều đáp án (MC multiple) | `max(đúng − sai, 0) / số đáp án đúng × 100` |
| Re-order Paragraphs | `số cặp liền kề đúng / (số đoạn − 1) × 100`. Cặp đúng khi `đoạn[i+1] = đoạn[i] + 1` |
| Fill-blanks kéo thả / dropdown | `số ô đúng / tổng số ô × 100` |
| Fill-blanks gõ tay (Listening) | `số ô đúng / tổng số ô × 100`. Bỏ qua hoa thường và khoảng trắng thừa |
| Highlight Incorrect Words | `max(từ chọn đúng − từ chọn sai, 0) / số từ đúng × 100` |
| Write From Dictation | `LCS(từ chuẩn, từ đã viết) / số từ chuẩn × 100` |

- LCS là dãy con chung dài nhất, nên từ sai thứ tự hoặc lặp lại không được tính.
- Đáp án chuẩn bị lỗi định dạng thì câu đó ra 0, không bao giờ ra 100.
- Kết quả làm tròn về số nguyên.

### 1.2 Câu chấm theo tiêu chí (`RubricScorer`, 10 dạng)

Công thức mặc định:

```
Điểm câu = làm tròn( Σ điểm đạt ÷ Σ điểm tối đa × 100 )
```

Thứ tự khi chấm:

1. Kiểm tra từng điểm tiêu chí: phải có, là số nguyên trong thang; ngoài thang thì báo lỗi, không tự kẹp.
2. **Cổng điểm 0 (gate):** tiêu chí có gate bằng 0 thì cả câu được 0, không tính công thức (Score Guide tr. 8).
3. Tính công thức của dạng bài; dạng không có công thức riêng dùng công thức mặc định.
4. Làm tròn về số nguyên theo kiểu làm tròn của dạng bài, rồi giữ trong khoảng 0–100.

Không còn trọng số tiêu chí: tiêu chí có điểm tối đa càng cao thì càng nặng trong công thức mặc định.

Thang và gate theo PTE Academic Test Taker Score Guide (bản 2026, tr. 15–44).

#### Công thức riêng cho từng dạng bài

Công thức điểm câu nằm trong **phiên bản rubric** (cùng với thang và gate), nên đổi công thức đi qua quy trình soạn → duyệt → kích hoạt như mọi thay đổi rubric khác.

- Khối dùng được: `[tiêu chí: đạt]`, `[tiêu chí: tối đa]`, `+ − × ÷`, `( )`, số. Không có Σ. Cổng và làm tròn nằm ngoài công thức.
- Kiểu làm tròn (dùng chung với công thức điểm kỹ năng): làm tròn nửa lên (HALF_UP, mặc định: 2,5 → 3) và làm tròn nửa xuống (HALF_DOWN: 2,5 → 2). Hai kiểu chỉ khác nhau khi phần lẻ đúng bằng 0,5.
- Công thức riêng được thử trên các tổ hợp điểm của dạng bài trước khi lưu. Bị chặn lưu khi:

| Mã lỗi | Khi nào |
|---|---|
| `ITEM_FORMULA_INVALID` | Sai cấu trúc (thiếu số hạng, thiếu toán tử, ngoặc rỗng, biến không thuộc dạng bài…) |
| `ITEM_FORMULA_DIVIDE_BY_ZERO` | Có tổ hợp điểm làm công thức chia cho 0 |
| `ITEM_FORMULA_OUT_OF_RANGE` | Có tổ hợp điểm cho kết quả ngoài 0–100 |
| `ITEM_FORMULA_NOT_ALLOWED` | Đặt công thức cho dạng bài không chấm theo tiêu chí |

- Không thể thử mọi tổ hợp (ví dụ Read Aloud theo độ dài đoạn văn), nên lúc chấm không bao giờ lỗi vì công thức: kết quả > 100 giữ ở 100, < 0 giữ ở 0, chia cho 0 thì dùng công thức mặc định.
- Dấu vết chấm (`ScoreTrace`) lưu công thức và kiểu làm tròn đã dùng, nên điểm đã chấm vẫn giải thích được sau khi đổi phiên bản.
- Trang công khai "Về PTE" đọc công thức của phiên bản **đang hiệu lực** qua `GET /api/v1/scoring-rubrics/active/item-rules` và tính điểm thử qua `POST /api/v1/scoring-rubrics/active/item-scores`.

| Dạng | Tiêu chí (tối đa · nguồn) | Σ tối đa | Gate |
|---|---|---|---|
| Read Aloud | Content (N từ · máy), Pronunciation (5 · Azure), Oral Fluency (5 · Azure) | N + 10 | Không |
| Repeat Sentence | Content (3 · máy), Pronunciation 5, Oral Fluency 5 | 13 | Không |
| Describe Image, Re-tell Lecture, Respond to a Situation, Summarize Group Discussion | Content (6 · LLM), Pronunciation 5, Oral Fluency 5 | 16 | Content |
| Answer Short Question | Vocabulary (1 · máy so đáp án) | 1 | Không |
| Summarize Written Text | Content 4, Form 1 (máy), Grammar 2, Vocabulary 2 | 9 | Content, Form |
| Summarize Spoken Text | Content 4, Form 2 (máy), Grammar 2, Vocabulary 2, Spelling 2 | 12 | Content, Form |
| Write Essay | Content 6, Form 2 (máy), Development/Structure/Coherence 6, Grammar 2, General Linguistic Range 6, Vocabulary Range 2, Spelling 2 | 26 | Content, Form |

Bảng trên là cấu hình mặc định; phiên bản rubric đang hiệu lực có thể đổi thang và bật/tắt gate. Tiêu chí không ghi nguồn là do LLM chấm. Giám khảo có thể ghi đè điểm tiêu chí.

**Content do máy tính:**
- Read Aloud: N = số từ của đoạn văn; mỗi từ thay, bỏ sót hoặc chèn thêm là 1 lỗi; Content = `max(0, N − số lỗi)`.
- Repeat Sentence: đủ mọi từ đúng thứ tự = 3; ≥ 50% = 2; < 50% nhưng có ít nhất 1 từ = 1; không có = 0.
- Answer Short Question: transcript khớp một đáp án được chấp nhận = 1, ngược lại 0.

**Form do code đếm từ:**

| Dạng | Form 2 | Form 1 | Form 0 |
|---|---|---|---|
| Write Essay | 200–300 từ | 120–199 hoặc 301–380 từ | còn lại |
| Summarize Spoken Text | 50–70 từ | 40–49 hoặc 71–100 từ | còn lại |
| Summarize Written Text | (thang 1) | 5–75 từ và đúng một câu | còn lại |

Form cũng bằng 0 khi bài viết toàn chữ in hoa, không có dấu câu, hoặc chỉ gồm gạch đầu dòng.

#### Phiên bản rubric dùng để chấm

Thang tiêu chí, cổng, mô tả mức và công thức điểm câu lấy từ một phiên bản rubric. Phiên bản nào được dùng (`RubricResolver.examPin`):

1. **Kỳ thi**: phiên bản đang hiệu lực lúc sinh đề, ghim vào `exam_sessions.rubric_version_public_id` (`ExamPublishService.generate`, hoặc `SessionCreationService.create` với đường tạo cũ). Không có bản đang hiệu lực thì không sinh đề được (`EXAM_RUBRIC_NOT_ACTIVE`).
2. **Template**: kỳ thi sinh đề trước khi có ghim theo kỳ thi thì dùng `exam_definitions.rubric_version_public_id` của template. Template tạo mới không còn ghim.
3. **Bản đang hiệu lực** lúc chấm: khi cả hai đều trống, và với luyện tập.

Kích hoạt phiên bản mới không đổi kỳ thi đã sinh đề. AI, giám khảo và báo cáo cùng đọc theo thứ tự trên. Công thức điểm kỹ năng (mục 2) được ghim cùng lúc: bản đang hiệu lực lúc sinh đề vào `exam_sessions.skill_formula_public_id`. Không có bản đang hiệu lực thì không sinh đề được (`EXAM_SKILL_FORMULA_NOT_ACTIVE`). Điểm tạm của host, phần giải thích điểm và lúc phát hành đều dùng bản đã ghim (`ScoreAggregationService`); kỳ thi sinh đề trước khi có ghim này dùng bản đang hiệu lực lúc tính. Báo cáo đã phát hành giữ bản đã lưu trong snapshot. Luyện tập ghim công thức theo phiên luyện tập.

### 1.3 Quy đổi Azure sang mức Pearson 0–5 (bảng phiên bản 1)

- **Pronunciation** dùng `AccuracyScore`.
- **Oral Fluency** dùng `(FluencyScore + ProsodyScore) / 2`; không có Prosody thì chỉ dùng Fluency.
- Thiếu điểm Azure tính là 0; không làm tròn trước khi so ngưỡng.

| Điểm Azure | ≥ 90 | 75–< 90 | 60–< 75 | 45–< 60 | 30–< 45 | < 30 |
|---|---|---|---|---|---|---|
| Mức | 5 | 4 | 3 | 2 | 1 | 0 |

Bảng do nhóm tự đặt, **chưa hiệu chỉnh với điểm người chấm** (`calibrated = false`).

### 1.4 Ví dụ

Theo công thức mặc định và làm tròn gần nhất:

- Describe Image: Content 4, Pronunciation 3, Oral Fluency 2 → (4 + 3 + 2) / 16 = 56,25% → **56**. Content = 0 thì cả câu **0**.
- Read Aloud đoạn 50 từ, 5 lỗi, Pronunciation 3, Oral Fluency 2 → (45 + 3 + 2) / 60 = 83,3% → **83**.

---

## 2. Gộp thành điểm kỹ năng và điểm tổng (`AggregationCore`)

### 2.1 Trung bình theo loại task

```
avgRaw(taskType) = Σ raw / (số câu có điểm + số câu bỏ trống)
```

- Câu bỏ trống (không có bản ghi trả lời) tính **0 điểm**.
- Câu AI đang chấm, hoặc dạng không chấm điểm (ví dụ Personal Introduction), không tính vào cả tử lẫn mẫu.

### 2.2 Điểm từng kỹ năng (10–90)

```
điểm kỹ năng = 10 + 80 × Σ( w × avgRaw / 100 ) / Σw
```

- `w` là trọng số của loại task theo kỹ năng đang tính: `speakingWeight`, `writingWeight`, `readingWeight`, `listeningWeight`.
- Chỉ tính loại task có `w > 0` và đã có `avgRaw`.
- Loại task bỏ trống hoàn toàn vẫn nằm trong công thức với `avgRaw = 0`.
- Kỹ năng bỏ trống hoàn toàn ra **10 điểm**.
- `Σw ≤ 0` thì hiển thị "—" (thiếu dữ liệu).
- Dạng tích hợp (ví dụ Write From Dictation: Writing 26, Listening 14) góp cùng một `avgRaw` vào mỗi kỹ năng với trọng số riêng; không chia đôi.

### 2.3 Điểm tổng

- Cùng công thức nhưng dùng `overallWeight` (trung bình 4 trọng số kỹ năng của loại task).
- Không phải trung bình cộng của 4 điểm kỹ năng (Score Guide tr. 6 cũng nêu điều này).
- Chỉ tính khi cả 4 kỹ năng đều được thi.

### 2.4 Làm tròn

HALF_UP về số nguyên.

### 2.5 Ví dụ

Writing có Summarize Written Text (w = 1, avgRaw = 60) và Write Essay (w = 2, avgRaw = 30):

```
10 + 80 × (1×0.6 + 2×0.3) / 3 = 10 + 80 × 0.4 = 42
```

---

## 3. Báo cáo đã phát hành

- Báo cáo phát hành lưu snapshot (`reportSnapshotJson`) và luôn đọc từ snapshot, không tính lại.
- Báo cáo đã phát hành mà không có snapshot trả về `AttemptScoreSummary(null, Map.of())`, tức không có điểm.

## 4. Nguồn mã

| Nội dung | File |
|---|---|
| Câu có đáp án sẵn | `scoring/internal/service/objective/*Scorer.java`, `ObjectiveScoringService.java` |
| Điểm câu theo tiêu chí | `scoring/rubric/RubricScorer.java`, `ItemFormula.java` |
| Kiểm tra công thức khi lưu | `scoring/internal/rubric/formula/**` |
| API công khai cho trang "Về PTE" | `scoring/internal/rubric/published/**` |
| Thang, gate, Form | `scoring/internal/rubric/catalog/**` |
| Quy đổi Azure | `scoring/internal/rubric/speech/SpeechBands.java`, `AzureBandMapping.java`, `catalog/AzureBandMappingCatalog.java` |
| Content đo bằng máy | `scoring/internal/rubric/speech/ReadAloudContent.java`, `RepeatSentenceContent` |
| Câu nói Azure, Azure + LLM, câu viết | `scoring/internal/vendor/azure/*`, `scoring/internal/vendor/gemini/scorer/*` |
| Gộp điểm, trọng số | `reporting/internal/service/aggregation/AggregationCore.java` |
