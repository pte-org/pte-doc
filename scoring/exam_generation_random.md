# Random đề thi từ template: tóm tắt thuật toán

Code Java dưới đây đã rút gọn để dễ đọc.

## 1. Tổng quan

```text
Template ──► (1) Bốc seed
             (2) Đọc template: có dạng câu nào, min và max mỗi dạng
             (3) Quyết định SỐ LƯỢNG câu mỗi dạng       ◄── dùng seed
             (4) Kiểm tra ngân hàng đủ câu (thiếu thì báo lỗi)
             (5) Bốc CÂU CỤ THỂ                          ◄── dùng seed
             (6) Lưu đề, seed và báo cáo
```

## 2. Seed là gì?

Seed là **điểm xuất phát** của bộ sinh số ngẫu nhiên. Cùng seed thì `Random` trả ra đúng một dãy số, theo đúng thứ tự. Nhờ lưu seed nên có thể tạo lại đúng đề đã ra.

Code trộn thêm tên dạng câu bằng phép XOR (`^`) để mỗi dạng có một dãy số riêng:

```java
seed ^ taskTypeKey.hashCode()   // hashCode() đổi chữ "READ_ALOUD" thành số
```

## 3. Quyết định số lượng câu

| Điều kiện | Cách dùng |
|---|---|
| Template có khung thời gian **và** đề đủ 4 kỹ năng | Cách B |
| Các trường hợp còn lại | Cách A |

### Cách A: random đơn giản

```java
Random r = new Random(seed ^ taskTypeKey.hashCode());
n = min + r.nextInt(max - min + 1);
```

Ví dụ: Read Aloud 6–9 câu. `nextInt(4)` trả ra 0 đến 3, giả sử ra 2 thì n = 6 + 2 = **8 câu**.

### Cách B: cân theo khung thời gian

**Bước 1.** Thời gian một câu:

```java
seconds = prepSeconds + responseSeconds + stimulusSeconds;  // stimulus = audio phát trước khi tính giờ
```

**Bước 2.** Với mỗi phần (Speaking & Writing, Reading, Listening), liệt kê mọi tổ hợp số câu có tổng thời gian nằm trong khung.

**Bước 3.** Cho trọng số: càng gần giữa khung càng lớn.

```java
distance = (total - middle) / halfWidth;               // 0 = giữa khung, ±1 = mép khung
weight   = Math.exp(-2.0 * distance * distance)        // giữa = 1, mép ≈ 0.135
           / soToHopCungTongThoiGian;
```

**Bước 4.** Ghép 3 phần lại (trọng số nhân với nhau), rồi bốc **một** cách ghép:

```java
target = Seeds.random(seed).nextDouble() * totalWeight;
// cộng dồn trọng số từng cách ghép, cộng đến khi >= target thì chọn cách đó
```

Ngoài ra:

- Ưu tiên các cách ghép không vượt tổng thời gian tối đa. Không có cách nào thoả thì bỏ qua giới hạn này.
- Né trường hợp tất cả đều min hoặc đều max, nếu còn lựa chọn khác.
- Quá 5 triệu tổ hợp, hoặc có phần không tổ hợp nào lọt khung: **không báo lỗi**, quay về cách A.

**Ví dụ.** Khung 7–11 phút. Dạng X: 2 phút/câu, 1–3 câu. Dạng Y: 3 phút/câu, 1–2 câu.

| (X, Y) | Tổng | Trọng số | Xác suất | Đoạn cộng dồn |
|---|---|---|---|---|
| (1, 2) | 8 phút | 0,61 | 26% | 0 → 0,61 |
| (2, 1) | 7 phút | 0,14 | 6% | 0,61 → 0,74 |
| (2, 2) | 10 phút | 0,61 | 26% | 0,74 → 1,35 |
| (3, 1) | 9 phút | 1,00 | 43% | 1,35 → 2,35 |

(1, 1) = 5 phút và (3, 2) = 12 phút bị loại vì ngoài khung. Giả sử `nextDouble()` = 0,7 thì target = 0,7 × 2,35 = 1,65, chọn **(3, 1)**.

## 4. Bốc câu cụ thể

Chỉ lấy câu đã duyệt, là phiên bản hiện hành và được phép dùng cho thi. Danh sách từ DB luôn xếp theo `public_id`, nên cùng seed sẽ xáo ra cùng kết quả.

### 4.1. Tránh câu lặp (nếu host bật), làm trước khi xáo

```java
fresh = pool bỏ các câu trung tâm đã dùng;
pool  = fresh.size() >= needed ? fresh : pool;
```

Câu mới không đủ thì lấy lại **toàn bộ**, không ưu tiên giữ câu mới. Ví dụ cần 5 câu, còn 4 câu mới: đề vẫn có thể lặp nhiều.

### 4.2. Không có tỉ lệ CEFR

```java
Collections.shuffle(candidates,
    new Random(seed ^ taskTypeKey.hashCode() ^ section.name().hashCode()));
// lấy N câu đầu, bỏ qua câu đã có trong đề
```

Ví dụ: `[Q1, Q2, Q3, Q4, Q5]`, cần 2 câu. Giả sử xáo ra `[Q4, Q1, Q5, Q2, Q3]` thì lấy **Q4, Q1**.

### 4.3. Có tỉ lệ CEFR

**Bước 1.** Chia chỉ tiêu theo **kỹ năng** (không phải theo dạng), không random.

```java
quota[level] = total * percent[level] / 100;   // lấy phần nguyên
// còn dư câu nào thì cho mức có phần lẻ lớn nhất
```

Ví dụ Reading 7 câu, B1 30%, B2 50%, C1 20%: 2,1 / 3,5 / 1,4, kết quả **2 / 4 / 1**.

**Bước 2.** Xáo câu trong từng mức của từng dạng:

```java
Collections.shuffle(ids,
    Seeds.random(seed ^ taskType.hashCode() ^ (level.ordinal() * 31L)));
```

**Bước 3.** Lấy từng câu một từ mức đang còn chỉ tiêu nhiều nhất. Hai mức bằng nhau thì thứ tự phân xử cũng do seed quyết định (`seed ^ skill.hashCode()`).

**Bước 4.** Mức cần lấy hết câu thì:

- Lấy mức gần nhất, cách đều thì lấy mức thấp hơn.
- Tỉ lệ chỉ gồm B1–C2 thì không lấy xuống dưới B1.
- Câu chưa gắn mức được dùng sau cùng.

> `Seeds.random(x)` là `new Random` có trộn seed trước, để các seed gần nhau (1, 2, 3) không cho kết quả gần giống nhau.

## 5. Khi nào cùng seed vẫn ra đề khác?

Khi đầu vào thay đổi:

- Ngân hàng câu: thêm, xoá, đổi trạng thái.
- Template hoặc tỉ lệ CEFR.
- Code chọn câu.
- Lịch sử câu đã dùng (khi bật "tránh câu lặp").

## 6. Code nằm ở đâu?

| File | Việc |
|---|---|
| [ExamBlueprintAssembler](../pte-api/app/src/main/java/com/pte/assessment/internal/service/ExamBlueprintAssembler.java) | Điều phối cả quy trình, cách A, bốc câu không CEFR |
| [CountSelector](../pte-api/app/src/main/java/com/pte/assessment/internal/service/assembly/CountSelector.java) | Chọn cách A hay B |
| [BalancedCountPlanner](../pte-api/app/src/main/java/com/pte/assessment/internal/service/assembly/BalancedCountPlanner.java), [PartCombos](../pte-api/app/src/main/java/com/pte/assessment/internal/service/assembly/PartCombos.java), [JointSearch](../pte-api/app/src/main/java/com/pte/assessment/internal/service/assembly/JointSearch.java) | Cách B |
| [StratifiedQuestionPicker](../pte-api/app/src/main/java/com/pte/assessment/internal/service/assembly/StratifiedQuestionPicker.java) | Bốc câu theo CEFR |
| [FreshQuestions](../pte-api/app/src/main/java/com/pte/assessment/internal/service/assembly/FreshQuestions.java) | Tránh câu lặp |
