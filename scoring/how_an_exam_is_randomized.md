# Cách hệ thống random ra một đề thi

Tài liệu này giải thích **toàn bộ quy trình random ra một đề** trong `pte-api`, từng bước, có ví dụ số và nguồn gốc công thức. Đã đối chiếu với code ở các file:

| File | Việc |
|---|---|
| `session/.../draft/ExamPublishService.java` | Bấm tạo đề, bốc seed |
| `assessment/.../ExamGenerationService.java` | Điều phối, lưu đề |
| `assessment/.../ExamBlueprintAssembler.java` | Điều phối các bước, dựng yêu cầu, bốc câu không CEFR |
| `assessment/.../assembly/CountSelector.java` | Chọn cách quyết định số câu |
| `assessment/.../assembly/BalancedCountPlanner.java`, `PartCombos.java`, `JointSearch.java` | Chia số câu theo khung thời gian |
| `assessment/.../assembly/StratifiedQuestionPicker.java`, `StratifiedDraw.java` | Bốc câu theo tỉ lệ CEFR |
| `assessment/.../assembly/FreshQuestions.java` | Tránh câu lặp |
| `assessment/.../assembly/Seeds.java` | Trộn seed (SplitMix64) |

Bản tóm tắt ngắn hơn: [exam_generation_random.md](exam_generation_random.md). Bản giải thích mọi thuật toán để ôn bảo vệ: [algorithms_defense_guide.md](algorithms_defense_guide.md).

---

## 1. Tóm tắt trong một đoạn

Khi host bấm tạo đề, hệ thống **bốc một số ngẫu nhiên 64-bit (seed)**. Từ seed đó, nó quyết định **mỗi dạng câu lấy bao nhiêu câu**, rồi quyết định **cụ thể những câu nào**. Hai quyết định này là chỗ duy nhất có ngẫu nhiên. Mọi thứ khác chỉ đọc cấu hình hoặc kiểm tra. Seed được lưu cùng đề, nên **dùng lại đúng seed thì ra lại đúng đề** (nếu ngân hàng câu và template chưa đổi).

Ba điều cần nhớ:

1. **Cả session làm chung một đề.** Ngẫu nhiên nằm ở việc "đề gồm những câu nào", không phải mỗi học viên một đề.
2. **Random chỉ chọn câu nào, không xáo thứ tự.** Thứ tự câu theo thứ tự của template.
3. **Chỉ hai bước dùng seed:** quyết định số câu (bước 4) và bốc câu cụ thể (bước 6).

---

## 2. Sơ đồ

```text
Host bấm "Tạo đề"
      │
      ▼
 [1] Bốc seed  ◄───────────────────────────  SecureRandom.nextLong()
      │
      ▼
 [2] Đọc template (task type, min, max, khung thời gian, tỉ lệ CEFR)
      │
      ▼
 [3] Dựng danh sách yêu cầu  (+ Personal Introduction cố định 1 câu)
      │
      ▼
 [4] Quyết định SỐ CÂU mỗi dạng  ◄──────────  dùng seed
      │      ├─ Cách B: cân theo khung thời gian
      │      └─ Cách A: random đơn giản min–max
      ▼
 [5] Kiểm tra kho đủ câu  ──── thiếu ──►  báo lỗi, không ra đề
      │
      ▼
 [6] Bốc CÂU CỤ THỂ  ◄──────────────────────  dùng seed
      │      ├─ (tuỳ chọn) bỏ câu đã dùng
      │      ├─ Có tỉ lệ CEFR: chia chỉ tiêu rồi bốc theo mức
      │      └─ Không có: xáo bằng seed rồi lấy N câu đầu
      ▼
 [7] Lưu đề + seed + báo cáo cách chọn
```

---

## 3. Từng bước

### Bước 0. Host bấm tạo đề

- Session phải ở trạng thái DRAFT, có **khoá idempotency**, và **preflight** đạt.
- Session đã READY thì **phát lại kết quả cũ**, không bốc seed mới và không sinh đề mới. Một session chỉ có một đề đóng băng.

**Khoá idempotency** là một chuỗi do client gửi kèm yêu cầu (tham số `idempotencyKey` của API tạo đề), có ý nghĩa "đây là *một* lần bấm nút, nếu yêu cầu bị gửi lại thì đừng làm lần thứ hai". Ở luồng này code **chỉ bắt buộc có khoá, không lưu khoá**; việc chống tạo đề hai lần dựa vào hai thứ khác: khoá dòng session trong DB khi xử lý (`findOwnedWithLock`) và kiểm tra trạng thái READY (đã tạo rồi thì trả kết quả cũ).

**Preflight** là bước kiểm tra trước khi tạo đề, trả về `ready = true` khi không có vấn đề nào. Code kiểm: kho đủ câu cho template (theo `maxCount` từng dạng, chỉ kiểm khi session chưa READY), gói đăng ký (subscription) còn dùng được, khung giờ của session nằm trong thời hạn gói, không trùng giờ với session khác dùng cùng gói, danh sách thí sinh không rỗng và có người đủ điều kiện, không có thí sinh bị chặn, không phải tất cả đều trùng lịch thi khác, và không vượt sức chứa.

### Bước 1. Bốc seed

```java
secureRandom.nextLong()   // ExamPublishService.generate
```

- Kết quả là một số `long` (khoảng −9,2×10¹⁸ đến +9,2×10¹⁸), ví dụ `-4821937502716483921`.
- `SecureRandom` lấy độ nhiễu từ hệ điều hành, không ai đoán trước được. Hệ thống dùng cùng loại này cho license key và mật khẩu.
- Số này **không phụ thuộc** giờ, tên ca thi hay người bấm. Mỗi lần tạo đề bốc một số mới.
- Đây là **nguồn ngẫu nhiên duy nhất**. Các bước sau chỉ biến số này thành đề theo công thức cố định.

**Tại sao lưu seed:** cùng seed cho cùng đề, nên kiểm tra lại, tái hiện lỗi và giải thích "vì sao đề này ra như vậy" được.

### Bước 2. Đọc template

Lấy template đang active, được ghim theo `publicId` của session, cùng phạm vi kỹ năng của session. Mỗi task type trong template có:

- `minCount`, `maxCount`: số câu tối thiểu và tối đa.
- `prepSeconds`, `responseSeconds`: thời gian chuẩn bị và trả lời một câu.
- Cả template có thể có **khung thời gian** (cho từng phần) và **tỉ lệ CEFR**.

### Bước 3. Dựng danh sách yêu cầu

Mỗi task type thành một dòng `(taskType, section, min, max)`, xếp theo thứ tự section rồi thứ tự task trong template. Thứ tự này sẽ là **thứ tự câu trong đề**.

Template không phải CUSTOM thì Speaking có thêm một dòng **Personal Introduction cố định 1 câu** (min = max = 1). Dòng này không nằm trong template nên không tham gia cân thời gian, luôn lấy 1 câu.

### Bước 4. Quyết định mỗi dạng lấy bao nhiêu câu (dùng seed)

`CountSelector` chọn một trong hai cách:

| Điều kiện | Cách |
|---|---|
| Template **có khung thời gian** và đề **đủ 4 kỹ năng** | **Cách B**: cân theo khung thời gian |
| Các trường hợp còn lại (không có khung, hoặc chỉ thi một số kỹ năng) | **Cách A**: random đơn giản |
| Cách B không lập được kế hoạch (không có tổ hợp lọt khung, hoặc quá 5 triệu tổ hợp) | Quay về **Cách A**, không báo lỗi |

Lý do chỉ dùng cách B khi đủ 4 kỹ năng: khung thời gian mô tả **cả một phần** của đề (ví dụ Reading), nên vô nghĩa khi đề chỉ có một kỹ năng.

#### Cách A: random đơn giản

```java
Random r = new Random(seed ^ taskTypeKey.hashCode());
n = min + r.nextInt(max - min + 1);
```

- `nextInt(k)` trả số nguyên từ 0 đến k − 1, nên `n` rơi đều trong [min, max].
- `seed ^ hashCode` (XOR) làm mỗi dạng câu có **một dãy số riêng**, không dùng chung dãy với dạng khác.
- *Ví dụ:* Read Aloud 6–9 câu → `nextInt(4)` ra 0–3. Giả sử ra 2 thì n = 6 + 2 = **8 câu**.

#### Cách B: cân theo khung thời gian

**Bài toán.** Mỗi phần của đề (Speaking & Writing, Reading, Listening) có một khung thời gian. Phải chọn số câu mỗi dạng sao cho tổng thời gian từng phần nằm trong khung, mà vẫn ngẫu nhiên, và đề không luôn ở mức ngắn nhất hay dài nhất.

**B.1. Thời gian một câu**

```text
giây/câu = prepSeconds + responseSeconds + stimulusSeconds
```

`stimulusSeconds` là thời gian phát audio trước khi bắt đầu tính giờ (Listening, Repeat Sentence...).

**B.2. Liệt kê tổ hợp hợp lệ.** Với mỗi phần, duyệt mọi bộ số câu `(n₁, n₂, ...)` với `minᵢ ≤ nᵢ ≤ maxᵢ`, giữ lại các bộ có tổng thời gian nằm trong khung. Duyệt theo chiều sâu và **cắt nhánh sớm** khi không thể vào khung nữa, để không tốn công duyệt vô ích.

**B.3. Chấm trọng số cho từng tổ hợp**

```text
d       = (tổng − giữa khung) / (nửa độ rộng khung)       d = 0 ở giữa, ±1 ở mép
weight  = exp(−2 × d²) / (số tổ hợp có cùng tổng thời gian)
```

**B.4. Ghép ba phần.** Trọng số của một cách ghép = **tích** ba trọng số của ba phần. Rồi:

- Chỉ giữ các cách ghép có tổng thời gian cả đề **không vượt** mức tối đa. Đây là giới hạn **mềm**: nếu không cách nào thoả thì bỏ giới hạn này.
- Cách ghép **toàn min** hoặc **toàn max** bị gán trọng số 0, nếu còn lựa chọn khác.

**B.5. Bốc một cách ghép (roulette)**

```java
target = Seeds.random(seed).nextDouble() * totalWeight;
// duyệt các cách ghép, cộng dồn trọng số, cách nào làm tổng cộng dồn >= target thì chọn
```

##### Ví dụ số

Khung 7–11 phút (giữa khung = 9, nửa độ rộng = 2). Dạng X: 2 phút/câu, 1–3 câu. Dạng Y: 3 phút/câu, 1–2 câu.

| (X, Y) | Tổng | d | Trọng số `exp(−2d²)` | Xác suất | Đoạn cộng dồn |
|---|---|---|---|---|---|
| (1, 2) | 8 phút | −0,5 | 0,61 | 26% | 0 → 0,61 |
| (2, 1) | 7 phút | −1 | 0,14 | 6% | 0,61 → 0,75 |
| (2, 2) | 10 phút | +0,5 | 0,61 | 26% | 0,75 → 1,36 |
| (3, 1) | 9 phút | 0 | 1,00 | 43% | 1,36 → 2,36 |

Hai tổ hợp bị loại vì ngoài khung: (1, 1) = 5 phút và (3, 2) = 12 phút. Mỗi tổng thời gian ở đây chỉ có một cách đạt nên phép chia bằng 1.

Giả sử `nextDouble()` = 0,7. Tổng trọng số = 2,36 nên `target` = 0,7 × 2,36 = **1,65**. Cộng dồn: 0,61 → 0,75 → 1,36 → 2,36. Mốc 2,36 là mốc đầu tiên vượt 1,65, nên chọn **(3, 1)**: X lấy 3 câu, Y lấy 1 câu.

##### Công thức từ đâu ra

| Thành phần | Nguồn gốc |
|---|---|
| `exp(−k·d²)` | Dạng **hàm Gauss** (đường cong hình chuông). Là nhân Gauss không chuẩn hoá `exp(−d²/(2σ²))`. |
| `k = 2` | **Hằng số team tự chọn** (`CLOSENESS_TO_MIDDLE`). Suy ra `σ² = 1/4`, `σ = 0,5` tính theo nửa độ rộng khung: mép khung cách giữa 2σ, và trọng số ở mép là `exp(−2) ≈ 0,135`, tức chỉ bằng 13,5% trọng số ở giữa. `k` càng lớn càng dồn về giữa khung. |
| Chia cho số tổ hợp cùng tổng | **Team tự chọn.** Để mỗi *thời lượng* khác nhau có khả năng được bốc ngang nhau, bất kể có bao nhiêu cách đạt tới nó. Không chia thì các tổng ở đầu ngắn của khung (rất nhiều cách) lấn át các tổng gần giữa (ít cách hơn). |
| Nhân ba trọng số | Ba phần được chọn độc lập, nên xác suất đồng thời bằng tích xác suất. |
| `target = U × W`, cộng dồn | **Roulette wheel selection**, một dạng *inverse transform sampling* cho phân phối rời rạc: chia trục [0, W) thành các đoạn dài tỉ lệ với trọng số, bốc điểm ngẫu nhiên rồi xem rơi vào đoạn nào. |
| Giới hạn 5 triệu tổ hợp | Team tự chọn, chặn thời gian duyệt. |

**Chia số lẻ thế nào?** Ví dụ có hai tổ hợp cùng tổng 8 phút: mỗi tổ hợp có trọng số 0,61/2 = 0,30, cộng lại vẫn 0,61. Nghĩa là "tổng 8 phút" nói chung có khả năng được bốc như cũ dù có bao nhiêu cách tạo ra nó.

### Bước 5. Kiểm tra ngân hàng đủ câu

Với mỗi dạng, đếm số câu đã duyệt trong kho và so với `n` ở bước 4. Thiếu thì ném lỗi `InsufficientQuestionBankException` kèm danh sách dạng thiếu (cần bao nhiêu, có bao nhiêu), **không ra đề**.

Lưu ý quan trọng: **bước 4 chỉ nhìn thời gian, không nhìn kho câu.** Kho thiếu câu thì báo lỗi ở bước 5, không lập lại kế hoạch với số câu ít hơn. Để tránh gặp lỗi này, bước preflight đã kiểm trước theo mức `maxCount` của từng dạng.

### Bước 6. Bốc câu cụ thể (dùng seed)

Chỉ lấy câu **đã duyệt, là phiên bản hiện hành và được phép dùng cho thi**. Danh sách từ DB luôn xếp cố định, nên cùng seed sẽ xáo ra cùng kết quả.

#### 6.1. Tránh câu lặp (nếu host bật)

Làm **trước khi xáo**, cho từng dạng:

```java
fresh = pool bỏ các câu trung tâm đã dùng ở các đề trước;
pool  = fresh.size() >= needed ? fresh : pool;
```

Đây là ưu tiên **mềm**: nếu câu mới không đủ `needed` thì lấy lại **toàn bộ** pool, không ưu tiên câu mới. *Ví dụ:* cần 5 câu, còn 4 câu mới → dùng cả pool, đề vẫn có thể lặp nhiều. Báo cáo của đề ghi lại số câu lặp.

#### 6.2. Không có tỉ lệ CEFR

```java
Collections.shuffle(candidates,
    new Random(seed ^ taskTypeKey.hashCode() ^ section.name().hashCode()));
// lấy N câu đầu, bỏ câu đã có trong đề
```

*Ví dụ:* kho có `[Q1, Q2, Q3, Q4, Q5]`, cần 2 câu. Giả sử xáo ra `[Q4, Q1, Q5, Q2, Q3]` thì lấy **Q4, Q1**. Một câu đã được chọn ở dạng khác thì bỏ qua, không lấy hai lần.

#### 6.3. Có tỉ lệ CEFR

Dùng `StratifiedQuestionPicker`. Bốn bước nhỏ:

**(a) Chia chỉ tiêu theo kỹ năng bằng largest remainder.** Không random.

```text
phần nguyên(mức) = floor(tổng × % / 100)
phần lẻ(mức)     = (tổng × %) mod 100
```

Số câu còn thiếu so với `tổng` giao lần lượt cho các mức có **phần lẻ lớn nhất** (hoà thì mức thấp hơn).

*Ví dụ:* Reading 7 câu, B1 30%, B2 50%, C1 20%.

| Mức | 7 × % / 100 | Phần nguyên | Phần lẻ | Chỉ tiêu |
|---|---|---|---|---|
| B1 | 2,1 | 2 | 10 | 2 |
| B2 | 3,5 | 3 | 50 | **4** (nhận câu dư) |
| C1 | 1,4 | 1 | 40 | 1 |

Tổng phần nguyên = 6, thiếu 1 câu → giao cho B2. Kết quả **2 / 4 / 1**, tổng đúng bằng 7.

*Tại sao không làm tròn từng mức?* Với 10 câu và tỉ lệ 33% / 33% / 34%, làm tròn riêng cho 3 + 3 + 3 = 9, thiếu một câu. Largest remainder luôn cho tổng đúng bằng số câu: 3 / 3 / 4.

*Tại sao chia theo kỹ năng, không theo từng dạng câu?* Mỗi dạng chỉ có vài câu, 30% của 2 câu là vô nghĩa. Gộp theo kỹ năng cho mẫu đủ lớn.

**(b) Xáo câu trong từng mức của từng dạng:**

```java
Collections.shuffle(ids, Seeds.random(seed ^ taskType.hashCode() ^ (level.ordinal() * 31L)));
```

Câu chưa gắn mức được xáo riêng và để dành dùng sau cùng.

**(c) Lấy từng câu một.** Duyệt từng dạng câu của kỹ năng, từng vị trí cần lấy. Mỗi lần:

1. Chọn mức **còn nhiều chỉ tiêu nhất** và dạng câu đó còn câu ở mức ấy. Hai mức bằng nhau thì thứ tự phân xử cũng do seed quyết định (`seed ^ skill.hashCode()`).
2. Lấy câu đầu của mức đó, trừ 1 chỉ tiêu.

*Ví dụ:* chỉ tiêu B1 = 2, B2 = 4, C1 = 1. Dạng MC single cần 4 câu, rồi Re-order cần 3 câu. Giả sử thứ tự phân xử do seed là B1 trước B2.

| Lần lấy | Chỉ tiêu còn (B1, B2, C1) | Mức được chọn | Lý do |
|---|---|---|---|
| MC 1 | (2, 4, 1) | B2 | còn nhiều nhất |
| MC 2 | (2, 3, 1) | B2 | còn nhiều nhất |
| MC 3 | (2, 2, 1) | B1 | B1 = B2, seed cho B1 trước |
| MC 4 | (1, 2, 1) | B2 | còn nhiều nhất |
| Re-order 1–3 | (1, 1, 1) | cả ba mức, mỗi mức một câu | thứ tự theo seed |

Cuối cùng chỉ tiêu về (0, 0, 0): đề có 2 câu B1, 4 câu B2, 1 câu C1, khớp chỉ tiêu.

**(d) Mức cần lấy mà dạng đó hết câu.**

- Lấy mức **gần nhất** còn câu (tính theo khoảng cách thứ bậc), cách đều thì lấy mức **thấp hơn**.
- Tỉ lệ chỉ gồm B1 đến C2 thì **không lấy xuống dưới B1**.
- Câu chưa gắn mức dùng sau cùng.
- Mọi lần phải lấy mức khác với mức cần được ghi vào báo cáo (`fallbacks`).

> `Seeds.random(x)` là `new Random` có trộn seed bằng SplitMix64 trước, để các seed gần nhau (1, 2, 3) không cho kết quả gần giống nhau. Xem mục 5.

### Bước 7. Lưu đề

- Mỗi câu nhận `orderIndex` tăng dần theo thứ tự của bước 3 (**không xáo thứ tự**).
- Đề được lưu thành một snapshot đóng băng, kèm: **seed**, phiên bản thuật toán, tham chiếu template (`id:version`) và **báo cáo cách chọn** (số câu mỗi dạng được quyết định ra sao, chỉ tiêu CEFR và thực tế, các lần lấy mức thay thế, số câu lặp).
- Sau đó session chuyển sang READY. Mọi thí sinh trong session làm chung đề này.

---

## 4. Ví dụ xuyên suốt

Template chỉ có Reading, hai dạng câu, có tỉ lệ CEFR, không có khung thời gian:

| Dạng | Số câu |
|---|---|
| MC single | 3–5 |
| Re-order | 2–3 |

Tỉ lệ CEFR: B1 30%, B2 50%, C1 20%.

| Bước | Diễn ra thế nào |
|---|---|
| 1 | Seed = `-4821937502716483921` |
| 2–3 | Hai yêu cầu: MC single (3–5), Re-order (2–3), theo thứ tự template |
| 4 | Không có khung thời gian nên dùng cách A. MC single: `3 + nextInt(3)` ra 4 câu. Re-order: `2 + nextInt(2)` ra 3 câu. Tổng Reading = 7 câu |
| 5 | Kho có 40 câu MC single và 25 câu Re-order đã duyệt, đủ |
| 6a | Chia chỉ tiêu 7 câu: B1 2, B2 4, C1 1 |
| 6b–c | Xáo câu từng mức bằng seed, rồi lấy từng câu từ mức còn nhiều chỉ tiêu nhất (bảng ở mục 6.3) |
| 7 | Đề gồm 4 câu MC single rồi 3 câu Re-order, mỗi câu là một câu cụ thể trong kho |

---

## 5. Seed và việc trộn seed

**Vấn đề.** `new Random(1)` và `new Random(2)` cho những giá trị đầu **gần giống nhau**. Nếu seed là các số nhỏ liền nhau thì các đề cũng gần giống nhau.

**Giải pháp** (`Seeds.random`): trộn seed bằng **SplitMix64** trước khi đưa vào `Random`.

```text
z = seed + 0x9E3779B97F4A7C15
z = (z XOR (z >>> 30)) × 0xBF58476D1CE4E5B9
z = (z XOR (z >>> 27)) × 0x94D049BB133111EB
kết quả = z XOR (z >>> 31)
```

| Thành phần | Nguồn gốc |
|---|---|
| Thuật toán SplitMix64 | Steele, Lea, Flood (2014), *Fast Splittable Pseudorandom Number Generators*, OOPSLA. Bản 64-bit phổ biến do Sebastiano Vigna công bố. |
| Hằng `0x9E3779B97F4A7C15` | Bằng 2⁶⁴ chia cho tỉ lệ vàng (1,618...), làm tròn thành số lẻ. |
| Hai hằng nhân và các bước dịch 30, 27, 31 | Hàm trộn bit của David Stafford ("Mix13", biến thể của bộ hoàn tất MurmurHash3). Mục đích: **hiệu ứng thác**, đổi 1 bit đầu vào làm khoảng một nửa số bit đầu ra đổi. |

Hai seed khác nhau dù liền kề cho dãy số không liên quan. Cùng seed vẫn luôn cho cùng dãy, nên tính tái hiện không mất.

**Điểm không đồng nhất trong code, nên biết nếu bị soi:** cách A (bước 4) và nhánh không CEFR (bước 6.2) dùng `new Random(seed ^ hash)` trực tiếp, còn planner (cách B) và `StratifiedQuestionPicker` dùng `Seeds.random`. Trên thực tế không gây vấn đề vì seed thật là số 64-bit ngẫu nhiên từ `SecureRandom`, không phải các số nhỏ liền nhau. Việc trộn SplitMix64 chỉ thật sự cần khi seed gần nhau (ví dụ khi test với seed 1, 2, 3).

---

## 6. Khi nào cùng seed vẫn ra đề khác

Seed chỉ là một trong các đầu vào. Cùng seed mà đề đổi khi:

- **Ngân hàng câu** thay đổi (thêm, xoá, đổi trạng thái duyệt).
- **Template** hoặc **tỉ lệ CEFR** thay đổi.
- **Code chọn câu** thay đổi.
- **Lịch sử câu đã dùng** thay đổi (khi bật "tránh câu lặp").

Vì vậy đề đã tạo được **lưu thành snapshot đóng băng**. Seed dùng để giải thích và kiểm tra lại, còn việc cho thí sinh làm bài luôn dùng snapshot, không sinh lại từ seed.

---

## 7. Giới hạn đã biết

1. Planner (cách B) **không nhìn kho câu**. Kho thiếu câu thì báo lỗi, không tự giảm số câu.
2. Cách B bị bỏ qua (quay về cách A, không báo lỗi) khi không có tổ hợp lọt khung hoặc quá 5 triệu tổ hợp. Đề sinh ra khi đó có thể không nằm trong khung thời gian.
3. "Tránh câu lặp" là ưu tiên mềm: không đủ câu mới thì vẫn lặp.
4. Tổng thời gian tối đa của đề là giới hạn mềm: không cách ghép nào thoả thì bỏ qua.
5. Các hằng số (`k = 2`, 5 triệu tổ hợp, ưu tiên mức thấp khi hoà) do team chọn, **chưa kiểm chứng bằng dữ liệu thật**.
6. Code còn một đường không seed (`assembleRandomBlueprint`, dùng `new Random()`), có vẻ là luồng cũ. Chưa xác nhận còn được dùng hay không.

---

## 8. Hỏi nhanh đáp nhanh

| Câu hỏi | Trả lời |
|---|---|
| Random ra đề là random cái gì? | Hai thứ: mỗi dạng lấy bao nhiêu câu, và cụ thể những câu nào. Thứ tự câu theo template, không random. |
| Mỗi học viên một đề khác nhau à? | Không. Một session có một đề đóng băng, mọi thí sinh làm chung. |
| Tại sao lưu seed? | Để tái hiện và giải thích đề đã ra. Cùng seed, cùng ngân hàng câu, cùng template thì cùng đề. |
| Tại sao không random thuần min–max mà có cách B? | Random thuần có thể cho đề quá dài hoặc quá ngắn so với khung thời gian của kỳ thi. Cách B ép đề vào khung và ưu tiên độ dài vừa phải. |
| Tại sao dùng hàm Gauss cho trọng số? | Để đề có độ dài vừa phải là phổ biến nhất, đề dài hoặc ngắn vẫn có thể ra nhưng hiếm hơn. `k = 2` là hằng số team chọn. |
| Tại sao largest remainder? | Làm tròn từng mức có thể ra tổng lệch. Largest remainder luôn cho tổng đúng bằng số câu cần. |
| Kho thiếu câu thì sao? | Báo lỗi kèm danh sách dạng thiếu, không ra đề. Preflight kiểm trước theo `maxCount`. |
| Tránh câu lặp có đảm bảo không lặp không? | Không. Chỉ ưu tiên: không đủ câu mới thì dùng lại toàn bộ pool. |
| Vì sao có `SplitMix64`? | Để seed nhỏ liền nhau (1, 2, 3) không cho đề gần giống nhau. Seed thật là số ngẫu nhiên 64-bit nên ít gặp vấn đề này. |
