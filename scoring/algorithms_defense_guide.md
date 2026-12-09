# Giải thích thuật toán để bảo vệ

Tài liệu ôn bảo vệ cho các thuật toán trong [algorithms_and_calculations.md](algorithms_and_calculations.md). Đã đối chiếu từng mục với code trong `pte-api`.

## 0. Cách đọc tài liệu

Mỗi thuật toán gồm 6 phần theo thứ tự:

1. **Bài toán**: vì sao cần nó.
2. **Vào / ra**: đầu vào là gì, đầu ra là gì.
3. **Cách chạy**: từng bước.
4. **Công thức từ đâu ra**: bảng từng thành phần, nguồn gốc của nó.
5. **Ví dụ số**: tự tính lại được trên giấy.
6. **Hội đồng có thể hỏi**: câu hỏi và câu trả lời ngắn.

### Ba loại nguồn gốc (rất quan trọng khi bị hỏi "con số này ở đâu ra")

| Nhãn | Nghĩa | Cách trả lời khi bị hỏi |
|---|---|---|
| **[CHUẨN]** | Công thức hoặc phương pháp có sẵn trong toán học, xử lý tín hiệu, mật mã, mạng máy tính. Có tên người, tên bài báo, tên tiêu chuẩn. | "Đây là phương pháp X của tác giả Y, chúng em áp dụng nguyên." |
| **[PTE]** | Luật chấm điểm của Pearson PTE Academic. Tôi dựa vào comment trong code (code ghi "PTE-standard", "Pearson's rule", "Score Guide pp.45–46") và **chưa đối chiếu với tài liệu gốc của Pearson**. | "Theo Score Guide của Pearson" + nên mở sẵn tài liệu đó để dẫn trang nếu bị hỏi tiếp. |
| **[TEAM]** | Hằng số hoặc quy tắc do team tự chọn, **chưa kiểm chứng bằng dữ liệu thật**. | Nói thẳng: "đây là tham số team chọn ban đầu, có thể chỉnh trong cấu hình, chưa hiệu chuẩn". Đừng giả vờ là chuẩn. |

Bài học khi bảo vệ: **hội đồng không trừ điểm vì tham số là lựa chọn của team**, nhưng sẽ trừ điểm nếu bạn nói nó là chuẩn mà không dẫn được nguồn. Hãy phân biệt rõ ba nhãn trên.

## Mục lục

| Nhóm | Thuật toán |
|---|---|
| A. Chấm điểm | A1 Điểm kỹ năng 10–90 · A2 Trắc nghiệm · A3 Re-order · A4 Điền chỗ trống · A5 Highlight incorrect words · A6 Write From Dictation (LCS) · A7 Azure sang band · A8 Median-of-3 |
| B. Ra đề | B1 Seed · B2 Seeds (SplitMix64) · B3 Chia số câu theo khung thời gian · B4 Chọn câu theo CEFR (largest remainder) |
| C. Audio và AI | C0 AudioNormalizer (resampling) · C1 SilenceChunker · C2 ProviderGuard |
| D. Báo cáo | D1 TrendCalculator · D2 SeatUtilisationRanking · D3 MetricsCalculator (Flesch-Kincaid) |
| E. Bảo mật | E1 Token bucket (RateLimitFilter, LoginThrottle) · E2 Mã hoá bài nộp RSA-OAEP + AES-GCM |
| Phụ lục | Bảng tổng hợp nguồn gốc mọi hằng số · Câu trả lời nhanh |

---

## A. Chấm điểm

### A1. Điểm kỹ năng 10–90 (`AggregationCore`)

**Bài toán.** Một bài thi có nhiều dạng câu (Read Aloud, Repeat Sentence, ...). Mỗi câu được chấm 0–100. Cần gộp thành **một điểm cho mỗi kỹ năng** (Speaking, Writing, Reading, Listening) trên thang 10–90 của PTE, và một điểm Overall.

**Vào / ra.**
- Vào: điểm từng câu (0–100); template đề, trong đó mỗi task type có một **trọng số riêng cho từng kỹ năng** (và một trọng số cho Overall).
- Ra: điểm mỗi kỹ năng (số nguyên 10–90); Overall nếu đủ cả 4 kỹ năng.

**Cách chạy.**

1. **Bước 1, trung bình theo task type.** Gom các câu cùng task type, tính trung bình `avg` (0–100).
   - Câu **bỏ trống** (không có dòng trả lời nào) tính là **0** và nằm trong mẫu số.
   - Câu **có dòng trả lời nhưng chưa có điểm** (AI đang chấm) thì **không** nằm trong trung bình.
2. **Bước 2, trung bình có trọng số.** Với mỗi task type có trọng số dương cho kỹ năng đang tính **và** có `avg`:
   - tử số += `w × avg / 100`
   - mẫu số += `w`
   - Task type chưa có `avg` bị bỏ khỏi **cả tử lẫn mẫu**.
3. **Bước 3, đổi sang thang 10–90:**

   `điểm = 10 + 80 × (Σ w·avg/100) / (Σ w)`, làm tròn half-up thành số nguyên.
4. Mẫu số bằng 0 thì trả "không đủ dữ liệu".

**Công thức từ đâu ra.**

| Thành phần | Nguồn gốc |
|---|---|
| `Σ(w × x) / Σw` | **[CHUẨN]** Trung bình có trọng số (weighted arithmetic mean) trong thống kê. Task nào quan trọng hơn thì `w` lớn hơn, đóng góp nhiều hơn. Chia cho `Σw` để kết quả vẫn nằm trong thang của `x`, bất kể tổng trọng số là bao nhiêu. |
| `avg/100` | Đưa điểm 0–100 về tỉ lệ 0–1, gọi là `r`. |
| `10 + 80 × r` | **Suy ra từ thang điểm PTE [PTE].** PTE Academic báo điểm từ 10 đến 90. Đường thẳng đi qua hai điểm (r = 0 → 10) và (r = 1 → 90) có phương trình `y = 10 + (90 − 10) × r = 10 + 80r`. Đây là phép nội suy tuyến tính (linear interpolation) giữa hai đầu thang. |
| Trọng số `w` của từng task type | **[TEAM]** Do template đề định nghĩa (cột trọng số mỗi kỹ năng được chuẩn hoá để tổng đúng 100 bằng `SkillWeightNormalizer`). Không phải hằng số trong code. |
| Câu trống = 0, câu chưa chấm = loại | **[TEAM]** Quy tắc nghiệp vụ. Lý do ở phần "Hội đồng có thể hỏi". |
| Làm tròn half-up, dùng `BigDecimal` | **[CHUẨN]** Làm tròn kiểu "5 trở lên thì lên" (như trường học dạy). `BigDecimal` tránh sai số dấu phẩy động của `double` (ví dụ `0.1 + 0.2 ≠ 0.3`). |

Kiểm tra hai đầu thang: tất cả `avg = 100` → `r = 1` → 90. Tất cả `avg = 0` → `r = 0` → 10. Học viên không làm gì → mọi kỹ năng ra 10 (code ghi rõ "10 floor").

**Ví dụ số** (Speaking, 3 task type).

| Task type | w | avg | w × avg / 100 |
|---|---|---|---|
| Read Aloud | 20 | 80 | 16 |
| Repeat Sentence | 15 | 60 | 9 |
| Describe Image | 25 | 70 | 17,5 |

- Tử = 16 + 9 + 17,5 = 42,5. Mẫu = 60. `r` = 0,7083.
- Điểm = 10 + 80 × 0,7083 = 66,67 → làm tròn thành **67**.

Nếu Describe Image **chưa có điểm**: bỏ nó khỏi cả hai tổng, tử = 25, mẫu = 35, `r` = 0,714, điểm = 67,1 → **67**.
Nếu **sai lầm tính nó là 0**: tử = 25, mẫu = 60, `r` = 0,4167, điểm = 43,3 → **43**. Chênh 24 điểm chỉ vì bài chưa chấm xong. Đó là lý do code tách "chưa chấm" khỏi "bỏ trống".

**Điểm không tính lại theo sự kiện.** Mỗi lần xem, hệ thống tính lại từ các điểm câu đang lưu. Hai chế độ:
- **Host xem trực tiếp** (provisional): câu chưa chọn nguồn điểm thì dùng điểm AI. Điểm tạm.
- **Báo cáo công bố**: chỉ dùng điểm đã chọn (`selectedScore`). Host **không công bố được** nếu còn câu chưa sẵn sàng (hiện thành danh sách blocker). Khi công bố, điểm được tính lần cuối, đóng băng thành snapshot JSON, lưu vào `ExamResult`, phát `AttemptPublishedEvent`. Template được ghim theo bài thi nên kích hoạt template mới không làm đổi điểm đã công bố.

**Hội đồng có thể hỏi.**
- *Tại sao câu bỏ trống tính 0 mà câu chưa chấm lại loại?* Bỏ trống là học viên không làm, điểm 0 là sự thật. Chưa chấm là hệ thống chưa biết điểm, tính 0 sẽ kéo điểm xuống sai (ví dụ trên chênh 24 điểm). Code phân biệt bằng cách đếm dòng trả lời: không có dòng = trống, có dòng nhưng chưa có điểm = chưa chấm.
- *Tại sao Overall cần đủ 4 kỹ năng?* Thiếu một kỹ năng thì Overall không có nghĩa so với thang PTE. Quy tắc trong code (`allFourTested`).
- *Có công thức nào bị chép hai nơi không?* Có: `PracticeScoreEstimator` chép lại cho mock test (khác một chút: câu bỏ qua tính 0, câu chấm lỗi bị loại và đếm riêng). Hai nơi phải sửa đồng bộ, hiện không có test tự động bắt lệch. Đây là nợ kỹ thuật đã biết.

---

### A2. Trắc nghiệm một và nhiều đáp án (`OptionAnswerScorer`)

**Bài toán.** Chấm câu chọn đáp án và quy về thang 0–100 chung với mọi dạng câu khác.

**Một đáp án.** Đúng = 100, sai = 0.

**Nhiều đáp án** (negative marking):

`điểm = max(đúng − sai, 0) / (số đáp án đúng thật) × 100`

**Công thức từ đâu ra.**

| Thành phần | Nguồn gốc |
|---|---|
| +1 mỗi lựa chọn đúng, −1 mỗi lựa chọn sai | **[PTE]** Code ghi "PTE-standard negative marking". |
| `max(…, 0)` (không âm) | **[PTE]** Cùng quy tắc: điểm một câu không âm. Với hệ thống còn có lý do kỹ thuật: điểm câu được trung bình theo task type rồi quy sang thang 10–90, điểm âm làm thang này mất ý nghĩa. |
| Chia cho số đáp án đúng, nhân 100 | **[TEAM]** Phép chuẩn hoá: điểm tối đa một học viên có thể đạt là "chọn đúng hết", tức bằng số đáp án đúng, nên chia cho đó để đưa về 0–100. |

**Ví dụ.** Câu có 3 đáp án đúng.
- Chọn 2 đúng + 1 sai: 2 − 1 = 1 điểm → 1/3 → **33**.
- Chọn 1 đúng + 2 sai: max(−1, 0) = 0 → **0**.
- Chọn tất cả 5 lựa chọn (3 đúng, 2 sai): 3 − 2 = 1 → **33**. Chiến thuật "chọn hết" bị phạt.

**Hội đồng có thể hỏi.** *Tại sao trừ điểm chọn sai?* Để chặn chiến thuật chọn bừa tất cả.

---

### A3. Re-order paragraphs

**Bài toán.** Học viên sắp xếp lại các đoạn văn. Chấm "đúng hết mới có điểm" thì quá khắt khe, cần điểm từng phần.

**Cách chạy.** Duyệt từng cặp đoạn đứng cạnh nhau `(i, i+1)` trong thứ tự học viên sắp. Cặp **đúng** khi `submitted[i+1] == submitted[i] + 1`. (Mỗi đoạn mang `orderIndex` là vị trí đúng của nó, nên đoạn đứng ngay sau đoạn k phải mang số k + 1.)

`điểm = số cặp đúng / (số đoạn − 1) × 100`

**Công thức từ đâu ra.**

| Thành phần | Nguồn gốc |
|---|---|
| 1 điểm cho mỗi cặp kề nhau đúng | **[PTE]** Code ghi "PTE-standard partial credit: 1 point per correctly-adjacent pair". |
| Mẫu số = số đoạn − 1 | Số cặp kề nhau tối đa của n đoạn là n − 1. Đạt tối đa khi mọi cặp đúng. |
| Điều kiện `next == current + 1` | **[TEAM]** Cách cài đặt: vì `orderIndex` là vị trí đúng cố định, kiểm tra từng cặp chỉ cần một lần duyệt. |

**Ví dụ.** 5 đoạn, thứ tự đúng 1-2-3-4-5. Học viên sắp `[2, 3, 1, 4, 5]`:
- (2,3): đúng. (3,1): sai. (1,4): sai. (4,5): đúng.
- 2 trên 4 cặp → **50**.

---

### A4. Điền chỗ trống

**Cách chạy.** Với mỗi ô trống, so đáp án học viên với đáp án đúng của ô đó.

`điểm = số ô đúng / tổng số ô × 100`

- Dạng chọn từ (kéo thả, dropdown): so `orderIndex` của lựa chọn với lựa chọn đúng ở ô đó.
- Dạng gõ chữ (Listening): chuẩn hoá (cắt khoảng trắng đầu cuối, gộp nhiều khoảng trắng, chữ thường) rồi so chuỗi.

**Nguồn gốc.** Công thức là tỉ lệ đơn giản, không có hằng số. Việc cho điểm từng ô (không cho "đúng hết hoặc không") là quy tắc nghiệp vụ **[TEAM]**; code không trích dẫn Pearson cho dạng này.

**Ví dụ.** 4 ô, đúng 3 → **75**.

**An toàn khi lỗi dữ liệu ("fails closed").** Đáp án chuẩn bị lỗi định dạng thì chấm **0**, không bao giờ vô tình cho điểm tối đa.

---

### A5. Highlight incorrect words

**Cách chạy.** Học viên tô các từ họ cho là sai trong transcript. Đáp án chuẩn là danh sách vị trí từ sai thật (đếm từ 0).

`điểm = max(từ sai chọn đúng − từ chọn nhầm, 0) / (số từ sai thật) × 100`

**Nguồn gốc.** **[PTE]** Code ghi "Pearson's rule is +1 for each expected selection and -1 for each unexpected selection, floored at zero for the item". Cùng cấu trúc với A2 nhiều đáp án.

**Ví dụ.** 3 từ sai thật. Học viên chọn 2 từ đúng + 1 từ nhầm → (2 − 1)/3 = **33**.

---

### A6. Write From Dictation: LCS

**Bài toán.** Học viên nghe một câu và gõ lại. Cần điểm từng phần dựa vào việc họ gõ đúng bao nhiêu từ **theo đúng thứ tự**.

**Vào / ra.** Vào: câu chuẩn và câu học viên gõ. Ra: 0–100.

**Cách chạy.**

1. **Chuẩn hoá:** chữ thường, tách theo khoảng trắng, bỏ dấu câu ở đầu và cuối mỗi từ.
2. **Tính LCS** (longest common subsequence, dãy con chung dài nhất): dãy từ dài nhất xuất hiện trong **cả hai** câu, giữ đúng thứ tự tương đối nhưng các từ không cần nằm liền nhau.
3. `điểm = độ dài LCS / số từ câu chuẩn × 100`

**Công thức từ đâu ra.**

| Thành phần | Nguồn gốc |
|---|---|
| Hệ thức truy hồi của LCS | **[CHUẨN]** Quy hoạch động kinh điển (xem sách *Introduction to Algorithms* của Cormen, Leiserson, Rivest, Stein, mục LCS). Cùng họ với thuật toán khoảng cách chỉnh sửa (Wagner–Fischer, 1974) và là nền của lệnh `diff` (Hunt–McIlroy, 1976). |
| Chia cho số từ câu chuẩn | Điểm tối đa (gõ đúng hết) có LCS bằng đúng số từ câu chuẩn, nên chia để ra 0–100. |
| Chọn LCS thay vì cách chấm khác | **[TEAM]** Code ghi: "the LCS prevents reordered or duplicated words from being counted as correct positions". Cách chấm của Pearson được mô tả là đếm từ đúng; LCS là cách xấp xỉ có giữ thứ tự do team chọn. `[xác nhận với team nếu cần nói chính xác cách PTE thật chấm]` |

**Hệ thức truy hồi.** Gọi `L[i][j]` là độ dài LCS của `i` từ đầu câu chuẩn và `j` từ đầu câu học viên:

- Nếu từ thứ `i` của câu chuẩn **bằng** từ thứ `j` của câu học viên: `L[i][j] = L[i−1][j−1] + 1` (ghép cặp hai từ này, cộng 1 vào kết quả của hai phần đầu).
- Nếu **khác**: `L[i][j] = max(L[i−1][j], L[i][j−1])` (bỏ từ cuối của một trong hai câu, lấy phương án tốt hơn).
- Cơ sở: `L[0][j] = L[i][0] = 0` (câu rỗng không có gì chung).

**Ví dụ số, tính đầy đủ bảng.** Câu chuẩn: `the cat sat on the mat` (6 từ). Học viên gõ: `cat the sat mat` (4 từ).

| Câu chuẩn \ Học viên | (rỗng) | cat | the | sat | mat |
|---|---|---|---|---|---|
| (rỗng) | 0 | 0 | 0 | 0 | 0 |
| the | 0 | 0 | 1 | 1 | 1 |
| cat | 0 | 1 | 1 | 1 | 1 |
| sat | 0 | 1 | 1 | 2 | 2 |
| on | 0 | 1 | 1 | 2 | 2 |
| the | 0 | 1 | 2 | 2 | 2 |
| mat | 0 | 1 | 2 | 2 | **3** |

LCS = 3 (ví dụ `the sat mat` hoặc `cat sat mat`). Điểm = 3/6 = **50**.

Trường hợp lặp từ: học viên gõ `mat mat mat` → LCS = 1 (câu chuẩn chỉ có một `mat`) → 1/6 = **17**. Lặp từ không được cộng.

**Độ phức tạp.** Thời gian O(n × m). Code chỉ giữ **hai hàng** của bảng (`previous` và `current`) vì mỗi ô chỉ phụ thuộc hàng trước và ô bên trái, nên bộ nhớ O(m). Câu dictation chỉ vài chục từ nên rất nhẹ.

**Tại sao không chọn cách khác.**
- *Đếm số từ trùng (không xét thứ tự):* gõ lộn thứ tự hoặc lặp từ vẫn được điểm cao.
- *So khớp từng vị trí (từ 1 với từ 1, từ 2 với từ 2):* nếu học viên bỏ sót một từ ở đầu thì mọi từ sau bị lệch một vị trí và mất gần hết điểm dù đúng gần hết. LCS chịu được thiếu/thừa từ.

---

### A7. Quy đổi Azure sang band 0–5 (`AzureBandMapping`)

**Bài toán.** Azure Speech trả điểm 0–100 cho từng tiêu chí; Pearson chấm Pronunciation và Oral Fluency theo **band 0–5**. Cần một bước quy đổi.

**Vào / ra.**
- Vào: `accuracy`, `fluency`, `prosody` của Azure (0–100).
- Ra: band 0–5 cho Pronunciation và cho Oral Fluency.

**Cách chạy.**

1. Pronunciation lấy từ `accuracy`.
2. Oral Fluency lấy từ `(fluency + prosody) / 2`. Nếu Azure không trả `prosody` thì chỉ dùng `fluency` (không bao giờ coi prosody thiếu là 0).
3. Điểm Azure thiếu thì coi là 0.
4. So với bảng ngưỡng. **Band = band cao nhất mà điểm ≥ ngưỡng của nó**; thấp hơn mọi ngưỡng thì band 0. So sánh dùng `≥` (bằng ngưỡng là đạt). Không làm tròn trước khi so.

**Bảng ngưỡng thật (phiên bản 1 trong `AzureBandMappingCatalog`).** Dùng chung cho cả Pronunciation và Oral Fluency:

| Band | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| Điểm Azure tối thiểu | dưới 30 | 30 | 45 | 60 | 75 | 90 |

**Công thức từ đâu ra.**

| Thành phần | Nguồn gốc |
|---|---|
| Band 0–5 và hai tiêu chí Pronunciation, Oral Fluency | **[PTE]** Score Guide của Pearson (code dẫn trang 45–46). |
| Điểm `accuracy`, `fluency`, `prosody` 0–100 | **Của Azure** (Pronunciation Assessment). Không phải của team. |
| Trung bình `(fluency + prosody)/2` | **[TEAM]** Giả định hai thành phần quan trọng ngang nhau cho độ trôi chảy. |
| Ngưỡng 30, 45, 60, 75, 90 | **[TEAM]** Chính code mô tả: "the team's first proposal: evenly spaced thresholds", **cách đều 15 điểm**, `calibrated = false`. Nghĩa là: chia khoảng 30–90 thành 4 bước đều nhau, chưa so với giám khảo thật. |
| Dùng chung một bảng cho hai tiêu chí | **[TEAM]** Code ghi "until rater data says otherwise" (cho đến khi có dữ liệu người chấm). |
| Bảng có số phiên bản, thêm bảng mới không sửa bảng cũ | **[TEAM]** Thiết kế để điểm cũ vẫn truy được là đã dùng bảng nào. |

**Ví dụ số.**
- `accuracy = 78` → 78 ≥ 75 nhưng < 90 → Pronunciation **band 4**.
- `accuracy = 75` → đúng bằng ngưỡng → **band 4** (so sánh `≥`). `accuracy = 74,9` → **band 3**.
- `fluency = 70`, `prosody = 80` → đầu vào = 75 → Oral Fluency **band 4**.
- Cùng bài nhưng Azure **không trả prosody** → đầu vào = 70 → **band 3**. Một yếu tố thiếu làm band tụt một bậc, điều này nên biết để trả lời.
- `accuracy = 25` → dưới mọi ngưỡng → **band 0**.

**Hội đồng có thể hỏi.**
- *Ngưỡng lấy từ đâu?* Là đề xuất ban đầu của team, cách đều nhau, chưa hiệu chuẩn (`calibrated = false`). Code và mọi màn hình hiển thị đều ghi rõ đây là **xấp xỉ, không phải phương pháp của Pearson**.
- *Làm sao hiệu chuẩn cho đúng?* Thu một tập bài nói đã có band của giám khảo, so band Azure với band người chấm, chỉnh ngưỡng cho độ lệch nhỏ nhất, phát hành bảng version 2. Điều này chưa làm được vì chưa có dữ liệu giám khảo.
- *Tại sao không dùng thẳng điểm Azure?* Vì Pearson dùng band 0–5, không phải 0–100, và học viên chuẩn bị thi PTE cần thấy kết quả theo thang đó.

---

### A8. Median-of-3 (chưa bật)

**Bài toán.** Điểm do LLM chấm có thể dao động giữa các lần chạy. Cần ổn định hoá.

**Cách chạy.** Chấm cùng một bài 3 lần. Với mỗi trait (ví dụ Content, Grammar, Vocabulary), sắp 3 điểm tăng dần và lấy giá trị **giữa**.

**Công thức từ đâu ra.**

| Thành phần | Nguồn gốc |
|---|---|
| Trung vị (median) | **[CHUẨN]** Thống kê bền vững (robust statistics): trung vị không bị ảnh hưởng bởi một giá trị ngoại lai, trung bình thì bị. |
| Số lần chạy = 3 | **[TEAM]** Số lẻ nhỏ nhất cho ra trung vị rõ ràng và chặn được đúng một lần chấm lệch. Tăng lên 5 sẽ chịu được 2 lần lệch nhưng tốn gấp rưỡi. |

**Ví dụ.**
- Content: 3, 5, 4 → sắp 3, 4, 5 → **4**.
- Có một lần lệch hẳn: 1, 4, 5 → trung vị **4** (trung bình = 3,33, bị kéo xuống).
- Trung vị của 3 số nguyên luôn là **một trong ba số đó**, nên không cần làm tròn.

**Quy tắc an toàn.** Thiếu một lần chạy thì **báo lỗi**, không thay bằng trung vị của hai lần còn lại (vì trung vị của hai số thực chất là trung bình).

**Hội đồng có thể hỏi.**
- *Đã dùng chưa?* **Chưa nối vào luồng chấm.** Lý do trong code: chưa đo được độ ổn định của LLM vì thiếu Gemini key, và việc bật hay không phụ thuộc kết quả đo đó.
- *Chi phí nếu bật?* Gọi AI gấp 3 lần.

---

## B. Ra đề

Bản chi tiết có ví dụ xác suất đầy đủ nằm trong [exam_generation_random.md](exam_generation_random.md). Ở đây giải thích **luồng đầy đủ theo code** và **nguồn gốc công thức**.

### B0. Luồng đầy đủ từ lúc host bấm tạo đề tới lúc có đề

Các file: `ExamPublishService.generate` → `ExamGenerationService.generateDeterministic` → `ExamBlueprintAssembler.assembleWithReport`.

| Bước | Việc | Dùng seed? |
|---|---|---|
| 0 | Host bấm tạo đề cho một session đang ở trạng thái DRAFT. Bắt buộc có khoá idempotency. Preflight phải đạt. Session đã READY thì **phát lại kết quả cũ**, không bốc seed mới. | Không |
| 1 | **Bốc seed** bằng `SecureRandom.nextLong()`. | Tạo seed |
| 2 | Lấy template đang active (ghim theo `publicId`) và phạm vi kỹ năng của session. | Không |
| 3 | **Dựng danh sách yêu cầu** (`buildRequirements`): mỗi task type của template thành một dòng (section, min, max), xếp theo thứ tự section rồi thứ tự task trong template. Template không phải CUSTOM thì Speaking có thêm **Personal Introduction cố định 1 câu**. | Không |
| 4 | **Quyết định số câu mỗi dạng** (`CountSelector`): template có khung thời gian **và** đề đủ 4 kỹ năng → `BalancedCountPlanner`. Ngược lại, hoặc planner không lập được kế hoạch → mỗi dạng bốc `min + nextInt(max − min + 1)` bằng `Random(seed ^ hash(taskType))`. | **Có** |
| 5 | **Kiểm tra ngân hàng đủ câu** (`checkStockOrThrow`): đếm câu đã duyệt từng dạng, thiếu thì ném `InsufficientQuestionBankException`. | Không |
| 6 | **Bốc câu cụ thể.** Có tỉ lệ CEFR → `StratifiedQuestionPicker`. Không có → xáo bằng seed rồi lấy N câu đầu. Nếu host bật "tránh câu lặp" thì lọc các câu đã dùng trước. | **Có** |
| 7 | **Lưu**: tạo blueprint, mỗi câu mang `orderIndex` tăng dần theo thứ tự của bước 3. Lưu kèm seed, phiên bản thuật toán, tham chiếu template và báo cáo cách chọn. | Chỉ ghi lại |

Bốn điều hay bị hỏi mà dễ trả lời sai:

1. **Một session chỉ có một đề đóng băng, mọi thí sinh trong session làm cùng đề.** Ngẫu nhiên nằm ở chỗ "đề này gồm những câu nào", không phải mỗi học viên một đề.
2. **Random chọn câu nào, không xáo thứ tự.** Thứ tự câu trong đề theo thứ tự của template.
3. **Planner chỉ nhìn thời gian, không nhìn kho câu.** Kho thiếu câu được kiểm sau ở bước 5 và **báo lỗi**, không lập lại kế hoạch với số câu ít hơn. Để tránh gặp lỗi này, preflight đã kiểm trước theo mức `maxCount` của từng dạng (`templateFeasibility`).
4. **Chỉ hai bước dùng seed ngẫu nhiên** (bước 4 và 6). Các bước còn lại chỉ đọc cấu hình hoặc đếm.

Ngoài ra code còn một đường **không seed** (`assembleRandomBlueprint`, dùng `new Random()` và bốc ngẫu nhiên trong DB), gọi từ `ExamGenerationService.generate`. Comment ghi `generateDeterministic` là đường "used by the new session flow", nên đường không seed là luồng cũ. `[xác nhận với team còn dùng không]`

Một điểm không đồng nhất trong code, nên biết nếu bị soi: bước 4 (nhánh `Random` đơn giản) và bước 6 (nhánh không có CEFR) dùng `new Random(seed ^ hash)` trực tiếp, còn planner và `StratifiedQuestionPicker` dùng `Seeds.random` (SplitMix64). Trên thực tế không gây vấn đề vì seed thật là số 64-bit ngẫu nhiên từ `SecureRandom`, không phải các số nhỏ liền nhau. Chỉ riêng việc trộn SplitMix64 mới cần thiết khi seed gần nhau (ví dụ khi test với seed 1, 2, 3).

### B1. Seed

**Bài toán.** Đề thi sinh ngẫu nhiên nhưng sau này phải **tạo lại được đúng đề đó** để kiểm tra, tái hiện lỗi và giải thích "vì sao đề này ra như vậy".

**Cách làm.** Khi host bấm tạo đề (`ExamPublishService.generate`), hệ thống bốc một số `long` bằng `SecureRandom.nextLong()` và lưu cùng đề. Mọi bước ngẫu nhiên sau đó đều đi ra từ số này, nên **cùng seed thì ra cùng đề**.

| Thành phần | Nguồn gốc |
|---|---|
| Bộ sinh ngẫu nhiên tất định từ seed | **[CHUẨN]** Bộ sinh số giả ngẫu nhiên (PRNG) luôn cho cùng dãy nếu cùng điểm xuất phát. |
| `SecureRandom` để bốc seed | **[CHUẨN]** Lấy entropy từ hệ điều hành, không đoán trước được. Hệ thống dùng cùng loại này cho license key, mật khẩu. Số có khoảng 2^64 giá trị nên gần như không trùng. |
| Trộn thêm `taskTypeKey.hashCode()` bằng XOR | **[TEAM]** Để mỗi dạng câu có một dãy số riêng, không dùng chung dãy với dạng khác. |

Điều kiện "cùng seed cùng đề": ngân hàng câu, template, tỉ lệ CEFR và code chọn câu không đổi; nếu bật "tránh câu lặp" thì lịch sử câu đã dùng cũng không đổi.

---

### B2. Seeds: SplitMix64

**Bài toán.** `new Random(1)` và `new Random(2)` cho những giá trị đầu **gần giống nhau**. Nếu seed là các số nhỏ liên tiếp thì các đề gần giống nhau. Cần "trộn" seed trước khi dùng.

**Cách chạy.** (hàm `Seeds.random`)

```
z = seed + 0x9E3779B97F4A7C15
z = (z XOR (z >>> 30)) × 0xBF58476D1CE4E5B9
z = (z XOR (z >>> 27)) × 0x94D049BB133111EB
kết quả = z XOR (z >>> 31)        → đưa vào new Random(kết quả)
```

**Công thức từ đâu ra.**

| Thành phần | Nguồn gốc |
|---|---|
| Thuật toán SplitMix64 | **[CHUẨN]** Steele, Lea, Flood (2014), *Fast Splittable Pseudorandom Number Generators*, OOPSLA. Bản 64-bit phổ biến do Sebastiano Vigna công bố. |
| Hằng `0x9E3779B97F4A7C15` | **[CHUẨN]** Bằng 2^64 chia cho **tỉ lệ vàng φ** (1,618...), làm tròn thành số lẻ. Cộng hằng này lặp đi lặp lại rải các giá trị đều trên vòng 2^64 (ý tưởng Weyl sequence). |
| Hai hằng nhân và các bước dịch 30, 27, 31 | **[CHUẨN]** Hàm trộn bit do David Stafford tìm ra (biến thể "Mix13" của bộ hoàn tất MurmurHash3). Mục đích: **hiệu ứng thác (avalanche)**, đổi 1 bit đầu vào làm khoảng một nửa số bit đầu ra đổi. |

**Kết quả.** Hai seed khác nhau dù liền kề (1 và 2) cho dãy số **không liên quan**. Cùng seed vẫn luôn cho cùng dãy, nên tính tái hiện không mất.

**Hội đồng có thể hỏi.** *Tại sao không dùng thẳng `new Random(seed)`?* Vì `java.util.Random` là bộ sinh đồng dư tuyến tính 48 bit; các seed gần nhau cho giá trị đầu gần nhau. Trộn bằng SplitMix64 loại bỏ tương quan đó với chi phí gần như bằng 0.

---

### B3. Chia số câu theo khung thời gian (`BalancedCountPlanner`, `PartCombos`, `JointSearch`)

**Bài toán.** Template cho mỗi dạng câu một khoảng số câu min–max và cho mỗi phần (Speaking & Writing, Reading, Listening) một **khung thời gian**. Phải chọn số câu mỗi dạng sao cho tổng thời gian từng phần nằm trong khung, và vẫn ngẫu nhiên.

**Cách chạy.**

1. **Thời gian một câu** = prep + response + stimulus (audio phát trước khi tính giờ).
2. **Liệt kê** mọi tổ hợp số câu của từng phần có tổng thời gian nằm trong khung (duyệt theo chiều sâu, cắt nhánh ngay khi không thể vào khung).
3. **Chấm trọng số** cho mỗi tổ hợp một phần:

   `weight = exp(−2 × d²) / (số tổ hợp cùng tổng thời gian)`
   với `d = (tổng − giữa khung) / (nửa độ rộng khung)`.
4. **Ghép 3 phần**, trọng số ghép = **tích** ba trọng số. Loại các ghép vượt tổng thời gian tối đa (giới hạn mềm: không có ghép nào thoả thì bỏ giới hạn). Gán trọng số 0 cho ghép "toàn min" và "toàn max" nếu còn lựa chọn khác.
5. **Bốc một ghép** theo trọng số:

   `target = U × tổng trọng số` (U là số ngẫu nhiên trong [0,1) từ seed). Cộng dồn trọng số từng ghép theo thứ tự, ghép nào làm tổng cộng dồn ≥ `target` đầu tiên thì được chọn.

**Công thức từ đâu ra.**

| Thành phần | Nguồn gốc |
|---|---|
| `exp(−k·d²)` | **[CHUẨN]** Dạng **hàm Gauss** (đường cong hình chuông, de Moivre–Gauss). Là nhân Gauss không chuẩn hoá: `exp(−d²/(2σ²))`. |
| `k = 2` (`CLOSENESS_TO_MIDDLE`) | **[TEAM]** Hằng số tự chọn. Suy ra: `k = 1/(2σ²) = 2` → `σ² = 1/4` → **σ = 0,5** (tính theo đơn vị nửa độ rộng khung). Nên mép khung cách giữa 2σ, và trọng số tại mép là `exp(−2) ≈ 0,135`, tức chỉ bằng ~13,5% trọng số ở giữa. Code ghi: "larger values hug the middle more". |
| `d` chuẩn hoá về ±1 | Chia cho nửa độ rộng khung để `d = 0` ở giữa, `d = ±1` ở hai mép, nên cùng một công thức dùng được cho mọi khung dài ngắn khác nhau. |
| Chia cho số tổ hợp cùng tổng | **[TEAM]** Code ghi lý do: để mỗi **thời lượng khác nhau** có khả năng được bốc ngang nhau bất kể có bao nhiêu cách đạt tới nó. Không chia thì các tổ hợp ở đầu ngắn của khung (rất nhiều cách) lấn át các tổ hợp gần giữa (ít cách hơn). |
| Nhân trọng số ba phần | **[CHUẨN]** Hai biến độc lập: xác suất đồng thời bằng tích xác suất. Ba phần được chọn độc lập về thời gian. |
| `target = U × W`, cộng dồn | **[CHUẨN]** Chọn có trọng số kiểu "bánh xe roulette" (roulette wheel selection, một dạng inverse transform sampling cho phân phối rời rạc): trục [0, W) chia thành đoạn dài tỉ lệ trọng số, bốc điểm ngẫu nhiên và xem rơi vào đoạn nào. |
| Giới hạn 5 triệu tổ hợp | **[TEAM]** Chặn thời gian duyệt. Vượt thì không lập kế hoạch cân thời gian, quay về random min–max đơn giản (không báo lỗi). |

**Ví dụ số.** Khung 7–11 phút (giữa = 9, nửa rộng = 2). Dạng X: 2 phút/câu, 1–3 câu. Dạng Y: 3 phút/câu, 1–2 câu. Mỗi tổng thời gian chỉ có một cách đạt nên phép chia bằng 1.

| (X, Y) | Tổng | d | Trọng số `exp(−2d²)` | Xác suất |
|---|---|---|---|---|
| (1, 2) | 8 | −0,5 | e^(−0,5) = 0,61 | 26% |
| (2, 1) | 7 | −1 | e^(−2) = 0,14 | 6% |
| (2, 2) | 10 | +0,5 | 0,61 | 26% |
| (3, 1) | 9 | 0 | 1,00 | 43% |

(1,1) = 5 phút và (3,2) = 12 phút ngoài khung nên bị loại. Tổng trọng số = 2,36. Giả sử U = 0,7 → `target` = 1,65. Cộng dồn: 0,61 → 0,75 → 1,36 → 2,36; vượt 1,65 ở ghép (3, 1), nên chọn **(3, 1)**.

Ví dụ cho phép chia: nếu có **hai** tổ hợp cùng tổng 8 phút, mỗi cái có trọng số 0,61/2 = 0,30, tổng vẫn 0,61. Nghĩa là "8 phút" nói chung có khả năng bốc như cũ, dù có bao nhiêu cách tạo ra nó.

**Hội đồng có thể hỏi.** *Tại sao không bốc đều giữa các tổ hợp?* Bốc đều khiến đề thường dài/ngắn lệch về phía có nhiều tổ hợp. Muốn đề có độ dài vừa phải là phổ biến nhất, vẫn cho phép dài/ngắn nhưng hiếm hơn.

---

### B4. Chọn câu theo CEFR: largest remainder (`StratifiedQuestionPicker`)

**Bài toán.** Template cho tỉ lệ mức độ CEFR (ví dụ B1 30%, B2 50%, C1 20%). Phải đổi tỉ lệ phần trăm thành **số câu nguyên** cho từng mức, tổng đúng bằng số câu cần.

**Cách chạy.**

1. **Chia chỉ tiêu** theo **kỹ năng** (không theo từng dạng câu):
   - `whole(mức) = floor(tổng × % / 100)` (phép chia số nguyên).
   - Số câu còn thiếu (tổng − Σ whole) giao lần lượt cho các mức có **phần lẻ lớn nhất**, `phần lẻ = (tổng × %) mod 100`. Hoà thì ưu tiên mức thấp hơn.
2. Xáo câu trong từng mức bằng seed.
3. Lấy từng câu một, mỗi lần từ mức đang còn **chỉ tiêu nhiều nhất** (hoà thì theo thứ tự xáo bằng seed). Mức hết câu thì lấy mức gần nhất (cách đều thì lấy mức thấp hơn). Tỉ lệ chỉ B1–C2 thì không lấy xuống dưới B1. Câu chưa gắn mức dùng sau cùng.

**Công thức từ đâu ra.**

| Thành phần | Nguồn gốc |
|---|---|
| Largest remainder | **[CHUẨN]** **Phương pháp Hamilton**, do Alexander Hamilton đề xuất năm 1792 để chia ghế quốc hội theo dân số; còn gọi là Hare–Niemeyer. |
| Dùng số nguyên và `mod 100` | **[TEAM]** Cài đặt chính xác, không dùng số thực nên không có sai số làm tròn. |
| Chia theo kỹ năng, không theo dạng câu | **[TEAM]** Mỗi dạng chỉ có vài câu (30% của 2 câu là vô nghĩa). Gộp theo kỹ năng cho mẫu đủ lớn để tỉ lệ có nghĩa. |
| Không lấy xuống dưới B1 khi tỉ lệ chỉ B1–C2 | **[TEAM]** Tránh nhét câu quá dễ vào đề cho người trình độ cao. |

**Ví dụ.** Reading 7 câu, B1 30%, B2 50%, C1 20%.

| Mức | 7 × % / 100 | Phần nguyên | Phần lẻ (7×% mod 100) | Sau khi chia dư |
|---|---|---|---|---|
| B1 | 2,1 | 2 | 10 | 2 |
| B2 | 3,5 | 3 | 50 | **4** |
| C1 | 1,4 | 1 | 40 | 1 |

Tổng phần nguyên = 6, thiếu 1 câu → giao cho B2 (phần lẻ lớn nhất, 50). Kết quả **2 / 4 / 1**, tổng 7.

**Tại sao không làm tròn từng mức?** Với ví dụ trên, làm tròn riêng (2,1 → 2; 3,5 → 4; 1,4 → 1) tình cờ cho tổng 7, vừa khớp. Nhưng với 10 câu và tỉ lệ 33% / 33% / 34% thì 3,3 → 3; 3,3 → 3; 3,4 → 3, tổng chỉ **9**, thiếu một câu. Largest remainder **luôn** cho tổng đúng bằng số câu: ở ca này phần nguyên là 3 + 3 + 3 = 9, thiếu 1, giao cho mức có phần lẻ lớn nhất (34%, phần lẻ 40) → 3 / 3 / 4.

---

## C. Audio và gọi AI

### C0. AudioNormalizer (chuẩn hoá và resampling)

**Bài toán.** Azure short-audio cần audio **16 kHz, mono, 16-bit PCM**. Học viên thu ở tốc độ lấy mẫu khác (thường 44,1 kHz hoặc 48 kHz) và có thể stereo. Phải đổi sang chuẩn đó mà không làm hỏng tiếng.

**Vào / ra.** Vào: file WAV. Ra: mảng mẫu 16 kHz mono. Giới hạn 180 giây (chặn bộ nhớ trên VPS 512 MB). Định dạng khác WAV (m4a, mp3, file hỏng) bị từ chối với lỗi vĩnh viễn `AUDIO_UNSUPPORTED`.

**Cách chạy.**

1. Đọc từng khối 64 KB, **trộn kênh bằng cách lấy trung bình** các kênh thành mono.
2. **Resampling** từ tần số vào `fin` xuống 16 kHz:
   - `step = fin / 16000` (mỗi mẫu ra tương ứng `step` mẫu vào).
   - `cutoff = min(1, 16000/fin) × 0,95`.
   - `halfWidth = ceil(16 / cutoff)`.
   - Mẫu ra thứ n = **trung bình có trọng số** của các mẫu vào lân cận `center = n × step`, với trọng số `w(|center − k|)` là nhân **windowed-sinc**, chia cho tổng trọng số.
3. Kẹp giá trị trong khoảng của số nguyên 16-bit.

**Công thức từ đâu ra.**

| Thành phần | Nguồn gốc |
|---|---|
| Hàm `sinc(x) = sin(πx)/(πx)` | **[CHUẨN]** Đáp ứng xung của bộ lọc thông thấp lý tưởng. Công thức nội suy **Whittaker–Shannon**: mọi tín hiệu giới hạn băng tần có thể dựng lại từ các mẫu bằng cách cộng các hàm sinc. |
| Phải lọc thông thấp trước khi giảm tần số | **[CHUẨN]** Định lý **Nyquist–Shannon**: tần số lấy mẫu 16 kHz chỉ biểu diễn được tới 8 kHz (Nyquist). Thành phần cao hơn mà không lọc sẽ bị "gập" xuống thành tạp âm giả (**aliasing**). |
| Hệ số 0,95 (`LOWPASS_FRACTION`) | **[TEAM]** Cắt thấp hơn Nyquist một chút (khoảng 7,6 kHz) làm vùng đệm, vì bộ lọc thực tế không cắt dứt khoát tại một tần số. |
| Cửa sổ **Blackman** `0,42 + 0,5·cos(πt) + 0,08·cos(2πt)` | **[CHUẨN]** Hệ số kinh điển của cửa sổ Blackman. Hàm sinc dài vô hạn; cắt cụt đột ngột gây gợn sóng (hiện tượng Gibbs). Cửa sổ làm hai đầu thoải xuống 0. |
| 16 điểm cắt không (zero crossings) mỗi bên | **[TEAM]** Cân bằng chất lượng và tốc độ (càng nhiều càng chính xác, càng chậm). |
| Chia cho tổng trọng số | **[TEAM]** Giữ độ khuếch đại bằng 1 (unity gain) kể cả ở hai đầu file, nơi thiếu mẫu lân cận. |
| Bảng kernel 512 bước mỗi mẫu + nội suy tuyến tính | **[TEAM]** Tối ưu: tính sẵn nhân một lần thay vì gọi `sin` mỗi lần. |
| Chuẩn 16 kHz mono 16-bit | Yêu cầu của **Azure** (theo comment trong code). Giọng nói chứa năng lượng chính dưới 8 kHz, nên 16 kHz đủ. |

**Ví dụ số.** Đổi 44,1 kHz xuống 16 kHz:
- `step = 44100/16000 = 2,756` mẫu vào cho mỗi mẫu ra.
- `cutoff = (16000/44100) × 0,95 = 0,3447`.
- `halfWidth = ceil(16/0,3447) = ceil(46,4) = 47`: mỗi mẫu ra dùng khoảng 47 mẫu vào mỗi bên.

---

### C1. SilenceChunker

**Bài toán.** Azure short-audio chỉ nghe tối đa khoảng 30 giây. Bài nói dài hơn phải cắt thành đoạn ≤ 28 giây **mà không cắt ngang một từ**.

**Vào / ra.** Vào: audio PCM 16 kHz mono (≤ 180 giây). Ra: danh sách đoạn, mỗi đoạn kèm thời điểm bắt đầu và độ dài.

**Cách chạy.**

1. Audio ≤ 28 giây: giữ nguyên một đoạn.
2. Chia thành **frame 20 ms** (320 mẫu ở 16 kHz), tính **RMS** mỗi frame.
3. Tính ngưỡng im lặng **tương đối** theo chính bản ghi:
   - `noise` = RMS ở percentile 10 (mức nền).
   - `speech` = RMS ở percentile 90 (mức giọng).
   - `ngưỡng = max(1, noise + 0,10 × (speech − noise))`.
   - Frame có RMS dưới ngưỡng là frame im lặng.
4. Từ đầu đoạn hiện tại, chỉ xét cửa sổ **giây 18 đến giây 28** của đoạn. Tìm khoảng lặng liên tục dài nhất trong cửa sổ:
   - Dài ≥ 10 frame (200 ms) → cắt ở **giữa** khoảng lặng.
   - Không có → cắt ở **frame yên nhất** trong cửa sổ.
5. Lặp lại cho phần còn lại tới khi còn ≤ 28 giây. Đoạn cuối toàn im lặng thì bỏ.

**Công thức từ đâu ra.**

| Thành phần | Nguồn gốc |
|---|---|
| `RMS = √( Σ mẫu² / N )` | **[CHUẨN]** Căn bậc hai trung bình bình phương (root mean square), thước đo "độ to hiệu dụng" của tín hiệu. Bình phương để âm và dương không triệt tiêu nhau. |
| Frame 20 ms | **[CHUẨN]** Thông lệ trong xử lý tiếng nói (khoảng 10–30 ms), vì trong khoảng ngắn đó tiếng nói gần như ổn định. |
| Percentile 10 và 90 | **[TEAM]** Ước lượng "mức nền" và "mức giọng" một cách **bền vững**: dùng percentile thay vì min/max để vài frame đột biến không làm lệch. |
| `ngưỡng = noise + 0,10 × (speech − noise)` | **[TEAM]** Nội suy tuyến tính: ngưỡng nằm 10% quãng đường từ mức nền lên mức giọng. Vì tính theo từng bản ghi nên bản ghi ồn nền cao vẫn có frame "im lặng" (một ngưỡng tuyệt đối cố định sẽ không có frame nào dưới nó). |
| `max(1, ...)` | **[TEAM]** Bản ghi im lặng số học (toàn 0) có ngưỡng tương đối = 0, mọi frame sẽ "không im lặng". Sàn bằng 1 xử lý ca này. |
| Cửa sổ 18–28 giây | **[TEAM]** 28 giây để chừa biên so với giới hạn ~30 giây của Azure. 18 giây để không cắt quá sớm (đoạn quá ngắn thì tốn nhiều lần gọi Azure, mỗi lần tính tiền). |
| Tối thiểu 10 frame (200 ms) | **[TEAM]** Chỉ coi là "ngừng nói" khi lặng đủ lâu, tránh nhầm với khoảng nghỉ giữa hai âm. |

**Ví dụ số.** Bản ghi 65 giây:
- Đoạn 1: cửa sổ giây 18–28. Giả sử khoảng lặng dài nhất là 0,5 giây từ giây 24,0 đến 24,5 → cắt ở giữa, giây **24,25**. Còn 40,75 giây > 28 nên cắt tiếp.
- Đoạn 2: cửa sổ tính từ chỗ cắt, tức giây 42,25 đến 52,25 của bản ghi. Giả sử cắt ở giây **47**. Còn 18 giây ≤ 28 nên dừng.
- Đoạn 3: 18 giây còn lại.
- Kết quả: 3 đoạn dài 24,25 s, 22,75 s, 18 s.

**Hội đồng có thể hỏi.** *Nếu người nói không ngừng nghỉ?* Có phương án dự phòng: cắt ở frame yên nhất trong cửa sổ.

---

### C2. ProviderGuard: retry và circuit breaker

**Bài toán.** Azure và Gemini có thể lỗi tạm thời (mạng, quá tải) hoặc sập hẳn. Mỗi lời gọi đều **tốn tiền**. Cần: (1) thử lại hợp lý khi lỗi thoáng qua, (2) ngừng gọi khi nhà cung cấp đang sập.

**Vào / ra.** Bọc **một** lời gọi HTTP (không bọc cả job). Ra là kết quả, hoặc lỗi nếu hết cách.

**Cách chạy.**

1. Lỗi **vĩnh viễn** (ví dụ yêu cầu sai): ném ngay, không thử lại, đặt lại bộ đếm lỗi (nhà cung cấp vẫn trả lời, vẫn sống).
2. Lỗi **tạm thời**:
   - Tăng bộ đếm lỗi liên tiếp.
   - Thời gian chờ = giá trị nhà cung cấp gợi ý (retry-after) nếu có, không thì **`min(2 × 2^(lần−1), 10)` giây** = 2, 4, 8, 10, 10...
   - Ném lỗi luôn nếu đã đủ **3 lần thử**, hoặc mạch đã mở, hoặc thời gian chờ không nằm gọn trong ngân sách còn lại của job (`AiJobBudget`).
   - Còn lại thì ngủ rồi thử lại.
3. **Circuit breaker**: sau **5 lần lỗi tạm thời liên tiếp**, mở mạch **60 giây**. Trong thời gian đó mọi lời gọi thất bại ngay với `PROVIDER_UNAVAILABLE`, không gửi request nào. Hết 60 giây, **một** lần lỗi nữa là mở lại.
4. Lỗi do **hết ngân sách job** không đếm vào breaker (hết giờ không có nghĩa nhà cung cấp hỏng).

**Công thức từ đâu ra.**

| Thành phần | Nguồn gốc |
|---|---|
| Exponential backoff `base × 2^(n−1)` | **[CHUẨN]** Binary exponential backoff, xuất phát từ mạng Ethernet (Metcalfe & Boggs, 1976) và là thông lệ khi gọi dịch vụ từ xa. Chờ lâu dần để nhà cung cấp kịp hồi phục, không dồn thêm tải khi họ đang quá tải. |
| Circuit breaker | **[CHUẨN]** Mẫu thiết kế do Michael Nygard mô tả trong sách *Release It!* (2007), được Martin Fowler phổ biến. Tên lấy từ cầu dao điện: sự cố thì ngắt mạch để bảo vệ phần còn lại. |
| 2 giây, trần 10 giây | **[TEAM]** Tự chọn. |
| 3 lần thử, 5 lần lỗi, mở 60 giây | **[TEAM]** Tự chọn, có thể đặt lại bằng cấu hình (`scoring.ai.retry-max-attempts`, `scoring.ai.breaker-threshold`). |
| Bọc từng request, không bọc cả job | **[TEAM]** Bài nói cắt thành nhiều đoạn, đoạn nào lỗi chỉ thử lại đoạn đó, không trả tiền lại cho đoạn đã chấm xong. |

**Ví dụ số.** Lỗi liên tiếp với `maxAttempts = 3`: lần 1 lỗi → chờ **2 s** → lần 2 lỗi → chờ **4 s** → lần 3 lỗi → ném lỗi (chờ 8 s chỉ xuất hiện nếu đặt nhiều lần thử hơn). Nếu nhà cung cấp sập, qua nhiều request sẽ đủ 5 lỗi liên tiếp, mạch mở, 60 giây sau đó mọi request bị từ chối **ngay lập tức**.

**Hội đồng có thể hỏi.** *Tại sao breaker quan trọng?* Khi nhà cung cấp sập, tiếp tục gửi chỉ tốn tiền và làm chậm hệ thống (chờ timeout). Thất bại nhanh tốt hơn.

---

## D. Báo cáo và thống kê

### D1. TrendCalculator

**Công thức:** `% thay đổi = (hiện tại − kỳ trước) × 100 / kỳ trước`, làm tròn 1 chữ số thập phân (half-up), tính bằng `BigDecimal`.

| Thành phần | Nguồn gốc |
|---|---|
| Công thức % thay đổi | **[CHUẨN]** Định nghĩa số học của "phần trăm thay đổi tương đối". |
| Kỳ trước = 0 thì trả `null` | **[TEAM]** Chia cho 0 không xác định; "+∞%" hay một con số bịa đều gây hiểu sai. Trả `null` để giao diện hiện "không có dữ liệu so sánh". |

**Ví dụ.** Kỳ trước 40 học viên, kỳ này 46 → (46 − 40) × 100 / 40 = **+15,0%**. Kỳ trước 0, kỳ này 5 → `null`.

---

### D2. SeatUtilisationRanking

**Bài toán.** Xếp hạng tenant theo tỉ lệ đã dùng chỗ `students / seatLimit`, đầy nhất xếp trước.

**Mẹo chính: so sánh phân số bằng nhân chéo.**

`a/b > c/d` ⇔ `a × d > c × b` (với b, d > 0).

| Thành phần | Nguồn gốc |
|---|---|
| Nhân chéo | **[CHUẨN]** Nhân hai vế với `b × d` (dương) giữ nguyên chiều bất đẳng thức. Lợi: chỉ dùng số nguyên, **không sai số số thực**, không chia nên không lo chia 0. |
| Chỉ xét tenant có `seatLimit > 0` | **[TEAM]** Giới hạn không dương thì tỉ lệ vô nghĩa. |
| Hoà thì xét nhiều học viên hơn, rồi tên | **[TEAM]** Để thứ tự luôn xác định, kết quả không đổi giữa các lần chạy. |
| Phần trăm hiển thị (làm tròn 1 chữ số) | Tính riêng bằng `BigDecimal`, **không** dùng để so sánh. |

**Ví dụ.** Tenant X: 30/100 (30%). Tenant Y: 7/20 (35%). So 30 × 20 = 600 với 7 × 100 = 700. 700 lớn hơn nên Y đầy hơn, xếp trước.

---

### D3. MetricsCalculator: Flesch-Kincaid

**Bài toán.** Đo độ khó của văn bản do AI sinh ra, để biết đoạn văn đó ở mức đọc hiểu nào.

**Công thức:**

`grade = 0,39 × (số từ / số câu) + 11,8 × (số âm tiết / số từ) − 15,59`

| Thành phần | Nguồn gốc |
|---|---|
| Công thức và ba hệ số 0,39, 11,8, −15,59 | **[CHUẨN]** Kincaid, Fishburne, Rogers, Chissom (1975), nghiên cứu cho Hải quân Mỹ; điều chỉnh từ chỉ số *Flesch Reading Ease* của Rudolf Flesch (1948). Các hệ số xuất phát từ hồi quy trên tài liệu huấn luyện thực tế, **không phải do team đặt**. |
| Ý nghĩa của hai tỉ số | Câu dài (từ/câu cao) và từ dài (âm tiết/từ cao) đều làm văn bản khó hơn. Kết quả xấp xỉ **lớp học ở Mỹ** cần để hiểu. |
| Đếm âm tiết bằng heuristic | **[TEAM]** Đếm nhóm nguyên âm liên tiếp, trừ "e" câm ở cuối từ, tối thiểu 1 âm tiết mỗi từ. Code ghi rõ: đếm chính xác cần từ điển, đây chỉ là xấp xỉ. |

**Ví dụ.** 100 từ, 5 câu, 150 âm tiết: 0,39 × 20 + 11,8 × 1,5 − 15,59 = 7,8 + 17,7 − 15,59 = **9,91** (khoảng lớp 10).

Lưu ý: công thức được xây dựng cho tiếng Anh; sai số của đếm âm tiết làm kết quả chỉ mang tính tham khảo. Field `sentenceCount` khai báo mà không dùng là sót lại.

---

## E. Bảo mật

### E1. Token bucket (RateLimitFilter và LoginThrottle)

**Mô hình.** Mỗi "xô" (bucket) chứa tối đa **N token** (sức chứa). Mỗi request lấy **1 token**. Hết token thì request bị từ chối. Token được nạp lại theo thời gian. Hai tham số điều khiển hành vi:
- **Sức chứa N** = số request được phép dồn **liên tiếp** (độ bùng nổ).
- **Tốc độ nạp** = số request **trung bình** được phép về lâu dài.

| Thành phần | Nguồn gốc |
|---|---|
| Thuật toán token bucket | **[CHUẨN]** Thuật toán điều tiết lưu lượng trong mạng máy tính. Ưu điểm so với "đếm số request mỗi giây": cho phép bùng nổ ngắn nhưng giữ tốc độ trung bình, và không bị lệch ở ranh giới giây. Hệ thống dùng thư viện **Bucket4j**, trạng thái lưu trong **Redis**. |
| Hạn mức cụ thể | **[TEAM]** Đặt trong cấu hình, không phải hằng số chuẩn. |

**1) RateLimitFilter** (chặn gọi API quá nhiều)

- Mỗi request lấy token ở **nhiều xô** theo thứ tự, dừng ở xô đầu tiên hết token: xô **theo user**, xô **theo tenant** (trần cao hơn), hoặc xô **theo IP** nếu chưa đăng nhập.
- Hết token → trả **HTTP 429** kèm `Retry-After: 1`.
- Trạng thái nằm trong **Redis**, nên nhiều instance API dùng chung một bộ đếm.
- Miễn giới hạn: `/actuator/health` (liveness probe) và webhook PayOS (đã xác thực bằng chữ ký), vì hai nơi này không được để bị bỏ đói.
- **Redis chết thì cho request đi qua** (fail-open), ghi log tối đa một dòng mỗi phút. Đánh đổi có chủ ý: mất giới hạn một lúc còn hơn trả lỗi cho mọi request.

**2) LoginThrottle** (chặn đoán mật khẩu)

- Mỗi cặp **(tài khoản, IP)** có một xô sức chứa **5**. Mỗi lần đăng nhập sai lấy 1 token. Hết token thì khoá.
- Nạp: `refillIntervally(5, 15 phút)`: sau 15 phút nạp lại **đủ 5 token một lần** (không nhỏ giọt).
- Đăng nhập đúng thì **xoá xô**, trả lại đủ lượt.
- Khoá bucket dùng **hash SHA-256 của username**, nên Redis không chứa username dạng rõ.
- Con số 5 lần và 15 phút: **[TEAM]**, đặt qua cấu hình `app.security.login.*`.

**Ví dụ.** Tài khoản `a@x.com` từ IP 1.2.3.4 sai mật khẩu 5 lần trong 15 phút → lần thứ 6 bị từ chối dù mật khẩu đúng, tới khi xô được nạp lại.

**Hội đồng có thể hỏi.**
- *Tại sao khoá theo cặp (tài khoản, IP) mà không chỉ theo tài khoản?* Kẻ lạ ở IP khác không thể cố tình gõ sai để khoá chủ tài khoản.
- *Kẻ tấn công đổi nhiều IP thì sao?* Mỗi IP mới có 5 lượt riêng. Lớp RateLimitFilter theo IP là lớp chặn thứ hai. Đây là giới hạn đã biết. `[xác nhận với team nếu có biện pháp khác]`

---

### E2. Mã hoá bài nộp: RSA-OAEP và AES-GCM

**Bài toán.** Bài nộp (đặc biệt bài nói, bài viết) được mã hoá từ phía client trước khi gửi; server phải giải mã và biết nếu nội dung bị sửa trên đường đi.

**Vào / ra.** Vào: `wrappedKey`, `iv`, `ciphertext` (đều Base64). Ra: nội dung bài nộp dạng chuỗi.

**Đây là mã hoá lai (hybrid encryption).**

1. Client sinh một **khoá AES ngẫu nhiên cho từng lần nộp**.
2. Client mã hoá bài nộp bằng **AES-GCM**.
3. Client "đóng gói" khoá AES bằng **khoá công khai RSA** của server (RSA-OAEP).
4. Server dùng **khoá riêng RSA** mở khoá AES, rồi giải mã bằng AES-GCM.

**Nguồn gốc từng thành phần.**

| Thành phần | Nguồn gốc |
|---|---|
| RSA (bất đối xứng) | **[CHUẨN]** Ai cũng mã hoá được bằng khoá công khai, chỉ server giải được. Nhưng chậm và chỉ mã hoá được dữ liệu nhỏ, nên chỉ dùng để chuyển khoá AES. |
| OAEP, SHA-256, MGF1-SHA256 | **[CHUẨN]** Kiểu đệm RSA-OAEP của Bellare & Rogaway (1994), chuẩn hoá trong PKCS#1 (RFC 8017). An toàn hơn kiểu đệm PKCS#1 v1.5 cũ. |
| AES-GCM | **[CHUẨN]** Chuẩn NIST SP 800-38D. AES nhanh, mã hoá được dữ liệu lớn. Chế độ **GCM** vừa mã hoá vừa **xác thực**: ai sửa bản mã thì thẻ xác thực sai và giải mã **thất bại**. |
| IV 96 bit, thẻ 128 bit | **[CHUẨN]** NIST khuyến nghị IV 96 bit cho GCM; thẻ 128 bit là độ dài đầy đủ, mạnh nhất. |
| Lý do dùng thêm lớp này khi đã có HTTPS | Code không nêu. Hợp lý nhất là phòng thủ nhiều lớp (bài nộp không lộ ở proxy hay log trung gian). `[xác nhận với team lý do thiết kế gốc]` |

**Xử lý lỗi.** Mọi lỗi (Base64 hỏng, IV sai độ dài, mở khoá RSA hỏng, thẻ GCM sai) đều trả về **một** lỗi 4xx và **không lưu gì**. Không để lọt thành lỗi 500.

**Điểm kỹ thuật hay bị hỏi.** SHA-256 và MGF1 phải **cấu hình giống nhau ở cả hai phía**. Lệch (mặc định của thư viện Dart khác Java) là lỗi tương tác phổ biến nhất khi client và server khác nền tảng, nên code ghi rõ tham số hai bên.

---

## Phụ lục 1. Bảng tổng hợp nguồn gốc mọi công thức và hằng số

| Công thức / hằng số | Giá trị | Nhãn | Nguồn |
|---|---|---|---|
| Thang điểm | 10–90 | PTE | Thang điểm PTE Academic |
| Đổi tỉ lệ sang thang | `10 + 80r` | CHUẨN | Nội suy tuyến tính hai đầu thang |
| Gộp task type | `Σw·x / Σw` | CHUẨN | Trung bình có trọng số |
| Trọng số mỗi task | theo template | TEAM | Template đề (chuẩn hoá tổng 100) |
| Trắc nghiệm nhiều đáp án | +1, −1, sàn 0 | PTE | Pearson (theo comment code) |
| Re-order | 1 điểm mỗi cặp kề đúng | PTE | Pearson (theo comment code) |
| Highlight incorrect words | +1, −1, sàn 0 | PTE | Pearson (theo comment code) |
| Dictation | LCS | CHUẨN + TEAM | Quy hoạch động CLRS; việc chọn LCS là của team |
| Band 0–5 | 5 ngưỡng | PTE | Score Guide, trang 45–46 |
| Ngưỡng Azure | 30, 45, 60, 75, 90 | TEAM | Cách đều 15, chưa hiệu chuẩn |
| Trung bình fluency và prosody | `(f + p)/2` | TEAM | Giả định hai thành phần ngang nhau |
| Median-of-3 | 3 lần chạy | CHUẨN + TEAM | Thống kê bền vững; số 3 do team chọn; chưa bật |
| Seed | `SecureRandom.nextLong()` | CHUẨN | JDK |
| SplitMix64 | 3 hằng 64-bit, dịch 30/27/31 | CHUẨN | Steele–Lea–Flood 2014, Stafford |
| Trọng số khung thời gian | `exp(−2d²) / số tổ hợp` | CHUẨN + TEAM | Hàm Gauss; `k = 2` (σ = 0,5) và phép chia do team chọn |
| Bốc có trọng số | `U × W`, cộng dồn | CHUẨN | Roulette wheel selection |
| Giới hạn tổ hợp | 5 triệu | TEAM | Chặn thời gian duyệt |
| Chia chỉ tiêu CEFR | largest remainder | CHUẨN | Phương pháp Hamilton (1792) |
| Resampling | windowed-sinc | CHUẨN | Whittaker–Shannon, Nyquist–Shannon |
| Cửa sổ Blackman | 0,42 / 0,5 / 0,08 | CHUẨN | Cửa sổ Blackman |
| Cắt thấp 0,95; 16 zero crossings | | TEAM | Tự chọn |
| RMS | `√(Σs²/N)` | CHUẨN | Định nghĩa |
| Frame, ngưỡng im lặng | 20 ms, percentile 10/90, 10% | CHUẨN + TEAM | Frame theo thông lệ; phần còn lại do team chọn |
| Cửa sổ cắt | 18–28 s; ≥ 200 ms lặng | TEAM | Biên an toàn dưới ~30 s của Azure |
| Backoff | `min(2·2^(n−1), 10)` giây | CHUẨN + TEAM | Ethernet 1976; 2 s và 10 s do team chọn |
| Breaker | 5 lỗi, mở 60 s, 3 lần thử | CHUẨN + TEAM | Nygard 2007; số do team chọn |
| % thay đổi | `(a−b)×100/b` | CHUẨN | Định nghĩa |
| Nhân chéo | `ad > cb` | CHUẨN | Tính chất bất đẳng thức |
| Flesch–Kincaid | 0,39; 11,8; −15,59 | CHUẨN | Kincaid et al. 1975 |
| Đếm âm tiết | nhóm nguyên âm, e câm | TEAM | Heuristic, xấp xỉ |
| Token bucket | | CHUẨN | Điều tiết lưu lượng mạng; Bucket4j |
| Khoá đăng nhập | 5 lần / 15 phút | TEAM | Cấu hình |
| RSA-OAEP, AES-GCM | SHA-256/MGF1, IV 96, tag 128 | CHUẨN | RFC 8017; NIST SP 800-38D |

## Phụ lục 2. Câu trả lời nhanh khi bị hỏi dồn

| Câu hỏi | Trả lời ngắn |
|---|---|
| Hệ thống có machine learning tự viết không? | Không. Chấm nói dùng Azure Speech, chấm viết dùng Gemini. Phần "thuật toán" là công thức, chọn và sắp xếp, xử lý audio, độ bền khi gọi AI, mã hoá và băm. |
| Công thức 10–90 lấy từ đâu? | Là trung bình có trọng số rồi đổi tuyến tính sang thang 10–90 của PTE: đường thẳng qua (0 → 10) và (1 → 90). |
| Điểm Pronunciation/Fluency chính xác tới đâu? | Là xấp xỉ: ngưỡng 30/45/60/75/90 do team đề xuất, cách đều nhau, chưa hiệu chuẩn với giám khảo thật (`calibrated = false`). |
| Cùng một bài chấm hai lần có ra cùng điểm không? | Câu objective: có (tất định). Câu do AI chấm: có thể lệch; Median-of-3 sinh ra để giảm, nhưng chưa bật. |
| Cùng seed có ra cùng đề không? | Có, nếu ngân hàng câu, template và code chọn câu không đổi. |
| Con số X là chuẩn hay tự chọn? | Tra bảng Phụ lục 1. Nhãn TEAM là tự chọn, nói thẳng là chưa kiểm chứng. |
| Hạn chế đã biết? | Ngưỡng Azure chưa hiệu chuẩn; Median-of-3 chưa bật; công thức 10–90 chép ở hai nơi; đếm âm tiết là heuristic; các hằng số retry/breaker/khung thời gian do team chọn; chưa khảo sát pte-app và pte-web. |
