# Cách hệ thống random ra một đề thi

Tài liệu này giải thích **toàn bộ quy trình random ra một đề** trong `pte-api`, từng bước, có ví dụ số và nguồn gốc công thức. Các ví dụ dùng **số thật của template chuẩn** khi có thể; chỗ nào là số giả định thì ghi rõ.

| Code chính                                                                                                                                                                                                                                                                                                                                               | Việc                                               |
| -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------- |
| [ExamPublishService](../../pte-api/app/src/main/java/com/pte/session/internal/service/draft/ExamPublishService.java)                                                                                                                                                                                                                                     | Host bấm tạo đề, bốc seed                          |
| [ExamGenerationService](../../pte-api/app/src/main/java/com/pte/assessment/internal/service/ExamGenerationService.java)                                                                                                                                                                                                                                  | Lấy template, điều phối, lưu đề                    |
| [ExamBlueprintAssembler](../../pte-api/app/src/main/java/com/pte/assessment/internal/service/ExamBlueprintAssembler.java)                                                                                                                                                                                                                                | Dựng danh sách yêu cầu, cách A, bốc câu không CEFR |
| [CountSelector](../../pte-api/app/src/main/java/com/pte/assessment/internal/service/assembly/CountSelector.java)                                                                                                                                                                                                                                         | Chọn cách A hay cách B                             |
| [BalancedCountPlanner](../../pte-api/app/src/main/java/com/pte/assessment/internal/service/assembly/BalancedCountPlanner.java), [PartCombos](../../pte-api/app/src/main/java/com/pte/assessment/internal/service/assembly/PartCombos.java), [JointSearch](../../pte-api/app/src/main/java/com/pte/assessment/internal/service/assembly/JointSearch.java) | Cách B: cân số câu theo khung thời gian            |
| [StratifiedQuestionPicker](../../pte-api/app/src/main/java/com/pte/assessment/internal/service/assembly/StratifiedQuestionPicker.java)                                                                                                                                                                                                                   | Bốc câu theo tỉ lệ CEFR                            |
| [FreshQuestions](../../pte-api/app/src/main/java/com/pte/assessment/internal/service/assembly/FreshQuestions.java)                                                                                                                                                                                                                                       | Tránh câu đã dùng                                  |
| [Seeds](../../pte-api/app/src/main/java/com/pte/assessment/internal/service/assembly/Seeds.java)                                                                                                                                                                                                                                                         | Trộn seed (SplitMix64)                             |

---

## 1. Tóm tắt

Khi host bấm **tạo đề**, hệ thống bốc **một số ngẫu nhiên 64-bit (seed)**. Từ seed đó, nó quyết định hai việc:

1. **Mỗi dạng câu lấy bao nhiêu câu** (ví dụ Fill in the Blanks lấy 6 câu).
2. **Cụ thể là những câu nào** trong kho.

Đây là hai chỗ duy nhất có ngẫu nhiên. Mọi thứ khác chỉ đọc cấu hình hoặc kiểm tra. Seed được lưu cùng đề.

Ba điều cần nhớ:

1. **Cả session làm chung một đề.** Không phải mỗi học viên một đề.
2. **Random chỉ chọn câu nào, không xáo thứ tự.** Thứ tự câu theo template.
3. **Seed không phải mã đề.** Mã đề là nhãn để gọi đề; seed là số đầu vào để dựng nội dung đề.

---

## 2. Sơ đồ

```text
Host bấm "Tạo đề"
      │
      ▼
 [0] Kiểm tra: DRAFT, có idempotencyKey, preflight đạt
      │
      ▼
 [1] Bốc seed  ◄────────────────────  SecureRandom.nextLong()
      │
      ▼
 [2] Đọc template (dạng câu, min–max, giây/câu, khung thời gian, tỉ lệ CEFR)
      │
      ▼
 [3] Dựng danh sách yêu cầu (+ Personal Introduction)
      │
      ▼
 [4] Quyết định SỐ CÂU mỗi dạng  ◄──  dùng seed
      │      ├─ Cách B: cân theo khung thời gian
      │      └─ Cách A: random đơn giản trong min–max
      ▼
 [5] Kiểm tra kho đủ câu ── thiếu ──►  báo lỗi, không ra đề
      │
      ▼
 [6] Bốc CÂU CỤ THỂ  ◄────────────  dùng seed
      │      ├─ (tuỳ chọn) ưu tiên câu chưa dùng
      │      ├─ Có tỉ lệ CEFR: chia chỉ tiêu rồi bốc theo mức
      │      └─ Không có: xáo bằng seed, lấy N câu đầu
      ▼
 [7] Lưu đề đóng băng + seed + báo cáo cách chọn
```

---

## 3. Từng bước

### Bước 0. Điều kiện để tạo đề

Khi host bấm **Tạo đề**, hàm `ExamPublishService.generate` chạy các cổng kiểm tra dưới đây **theo đúng thứ tự này** (đã đọc code). Qua hết cả sáu cổng mới đến bước bốc seed.

| #   | Cổng                                                                                | Không đạt thì                                                |
| --- | ----------------------------------------------------------------------------------- | ------------------------------------------------------------ |
| 1   | `idempotencyKey` có giá trị, không rỗng                                             | Từ chối ngay (`EXAM_GENERATION_KEY_REQUIRED`)                |
| 2   | Khoá dòng session trong DB (`findOwnedWithLock`), rồi kiểm tra tenant còn hoạt động | Request đến sau phải chờ; tenant không hoạt động thì báo lỗi |
| 3   | Session đã **READY**?                                                               | **Trả lại đề cũ** và dừng, không bốc seed mới                |
| 4   | Session đang **DRAFT**?                                                             | `GenerationNotReadyException` (chỉ DRAFT mới được tạo đề)    |
| 5   | **Preflight** đạt (`ready = true`)                                                  | `ExamPublishBlockedException` kèm danh sách lý do (`issues`) |
| 6   | Có phiên bản rubric đang active                                                     | `ExamRubricNotActiveException`                               |

Lưu ý: cổng 3 (READY) đứng **trước** cổng 4 (DRAFT) và trước preflight, nên session đã READY không bị preflight chạy lại khi bấm tạo đề lần nữa.

#### `idempotencyKey` và khoá dòng

**`idempotencyKey`** là một chuỗi do **frontend sinh** (tenant-web gọi `crypto.randomUUID()` rồi gửi qua tham số `idempotencyKey`). Ý nghĩa: "đây là _một_ lần bấm, gửi lại thì đừng làm lần hai".

Backend **chỉ kiểm khoá không rỗng, không lưu và không so sánh nó với gì**. Gửi lại với một UUID khác vẫn cho cùng kết quả. Việc chống tạo đề hai lần dựa vào hai thứ khác:

1. **Khoá dòng session** (`findOwnedWithLock`): khi host bấm hai lần liên tiếp (ví dụ mạng chậm), request thứ hai phải chờ request thứ nhất xong.
2. **Kiểm tra READY** (cổng 3): chờ xong thì request thứ hai thấy session đã READY và trả lại đề cũ.

Nếu không có khoá dòng, hai request đồng thời có thể cùng thấy DRAFT và cùng bốc seed. Một session chỉ lưu một phiên bản đề, nên đề của lần chạy sau sẽ ghi đè đề trước (suy luận từ code, chưa thử chạy hai request song song).

#### Preflight

**Preflight** (`ExamPublishService.preflightInternal`) trả về `ready = true` khi danh sách `issues` rỗng. Mỗi điều kiện không đạt thêm một mã lỗi vào `issues`, nên host thấy **toàn bộ** lý do trong một lần. `generate` ném `ExamPublishBlockedException` mang theo kết quả này. Hàm trả về `ExamPreflightResponse` gồm: `ready`, tình trạng kho theo template, danh sách thí sinh, `subscriptionReady`, `windowReady`, `overlapReady`, `issues`.

Các điều kiện, theo thứ tự trong code:

| #   | Kiểm tra                                                          | Điều kiện cụ thể                                                                                                                                                                                              | Mã lỗi khi không đạt                   |
| --- | ----------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------- |
| 1   | Kho đủ câu cho template                                           | Với mỗi dạng câu của các kỹ năng được chọn (gồm cả Personal Introduction ngầm), số câu **đã duyệt** trong kho ≥ `maxCount` của dạng đó. **Chỉ kiểm khi session chưa READY** (đề đã tạo thì không cần kho nữa) | `PREFLIGHT_TEMPLATE_POOL_INSUFFICIENT` |
| 2   | Gói đăng ký dùng được                                             | Subscription của session tồn tại, thuộc tenant, chưa xoá, trạng thái ACTIVE và chưa hết hạn (gói bắt đầu sau vẫn được)                                                                                        | `SESSION_SUBSCRIPTION_NOT_FOUND`       |
| 3   | Khung giờ nằm trong gói                                           | `opensAt` của session ≥ `startsAt` của gói **và** `closesAt` ≤ `expiresAt` của gói                                                                                                                            | `SESSION_WINDOW_OUTSIDE_SUBSCRIPTION`  |
| 4   | Không trùng giờ session khác                                      | Không có session khác **cùng gói**, đang SCHEDULED hoặc OPEN, mà khoảng giờ giao với session này. Session DRAFT hoặc READY không tính                                                                         | `SESSION_TIME_CONFLICT`                |
| 5   | Có thí sinh                                                       | Nguồn thí sinh (lớp, chương trình, học viên) cho ra ít nhất 1 học viên                                                                                                                                        | `PREFLIGHT_AUDIENCE_EMPTY`             |
| 6   | Có thí sinh đủ điều kiện                                          | Có học viên nhưng **ít nhất 1 người** ở trạng thái ELIGIBLE (không bị loại)                                                                                                                                   | `PREFLIGHT_AUDIENCE_NO_ELIGIBLE`       |
| 7   | Không thí sinh nào bị chặn vì trùng lịch                          | Học viên đã ghi danh kỳ thi khác (SCHEDULED hoặc OPEN) giao khung giờ bị loại với lý do `SCHEDULE_OVERLAP`. **Chỉ cần 1 người** là preflight không đạt                                                        | `PREFLIGHT_AUDIENCE_CONFLICT_BLOCKED`  |
| 8   | Không thí sinh nào thiếu ảnh                                      | Học viên còn lại phải có ảnh, ai thiếu bị loại với lý do `MISSING_PHOTO`                                                                                                                                      | `PREFLIGHT_AUDIENCE_MISSING_PHOTO`     |
| 9   | Không phải **tất cả** đều trùng lịch                              | Chốt chặn thứ hai: nếu mọi học viên ELIGIBLE đều đã ghi danh kỳ thi khác trùng giờ thì đề không ai thi được                                                                                                   | `PREFLIGHT_AUDIENCE_ALL_TIME_CONFLICT` |
| 10  | Không vượt sức chứa                                               | Số học viên ELIGIBLE ≤ `capacity` của session. Phần vượt bị loại với lý do `CAPACITY_EXCEEDED`                                                                                                                | `SESSION_CAPACITY_EXCEEDED`            |
| 11  | Danh sách thí sinh không đổi (chỉ khi session READY, lúc publish) | Tập ELIGIBLE hiện tại phải bằng tập đã lưu lúc tạo đề                                                                                                                                                         | `PREFLIGHT_AUDIENCE_CHANGED`           |

Các lý do một học viên bị loại khỏi danh sách (EXCLUDED), ngoài ba lý do đã nêu ở trên: `ALREADY_ASSIGNED` và `ALREADY_STARTED` (theo chính sách dùng lại đề `reusePolicy` trong cùng một series).

**Một học viên A trùng lịch thì B và C có thi được không?** Theo code, preflight **không đạt** ngay khi có 1 học viên bị đánh dấu `SCHEDULE_OVERLAP` (kiểm tra số 7), dù B và C hợp lệ. Host phải gỡ A khỏi danh sách (hoặc đổi giờ) thì mới tạo được đề. Kiểm tra số 9 là chốt chặn thứ hai, có comment giải thích là để tránh publish ra một kỳ thi không ai thi được. Hai kiểm tra này có điều kiện gần giống nhau; tôi chưa xác định được trường hợp nào chỉ kiểm tra số 9 bắt được mà số 7 không bắt được.

**Preflight có ghi vào DB.** Khi session đang DRAFT, preflight không chỉ đọc mà còn **lưu danh sách thí sinh** (các dòng `ExamRegistration`), chỉ thêm hoặc xoá phần chênh lệch nên chạy lại nhiều lần vẫn an toàn. Khi session đã READY, preflight chỉ đọc.

**Đã kiểm chứng bằng cách đọc code, chưa chạy:** thứ tự các cổng, các điều kiện và mã lỗi ở trên. Chưa thử hai request đồng thời, và chưa xác nhận từng mã lỗi hiển thị thế nào trên giao diện.

#### Kết quả của bước 0

Chỉ có ba kết cục:

| Tình huống                        | Kết quả                                                                                                                                                                                 |
| --------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Session đã READY                  | Trả lại **đề đã có** (replay), dừng, không tạo đề mới                                                                                                                                   |
| Một cổng hoặc preflight không đạt | Ném lỗi có mã (`EXAM_GENERATION_KEY_REQUIRED`, `GenerationNotReadyException`, `ExamPublishBlockedException` kèm danh sách `issues`, `ExamRubricNotActiveException`...), **không ra đề** |
| Mọi cổng đạt                      | Session đang DRAFT, preflight `ready = true`, có rubric đang active. Chuyển sang Bước 1                                                                                                 |

Bước 0 chưa tạo ra dữ liệu đề nào; chỉ quyết định "được đi tiếp hay không". Phụ tác dụng duy nhất: preflight ở trạng thái DRAFT lưu danh sách thí sinh (audience) vào các dòng `ExamRegistration`.

### Bước 1. Bốc seed

```java
secureRandom.nextLong()   // ExamPublishService.generate
```

**Seed là gì?** Một số `long` 64-bit (khoảng ±9,2×10¹⁸, ví dụ `-4821937502716483921`) dùng làm **điểm xuất phát**: từ seed, các bước sau sinh ra một dãy số trông ngẫu nhiên bằng công thức cố định. Cùng seed thì ra đúng cùng dãy, nên với cùng ngân hàng câu, template và lịch sử câu đã dùng thì ra đúng cùng đề; seed khác thì ra đề khác. Bản thân seed **không** do công thức sinh ra mà do `SecureRandom` bốc.

**Chỉ bốc một lần.** Seed được bốc **một lần duy nhất** cho mỗi lần tạo đề, ở `ExamPublishService.generate`, rồi truyền xuống mọi bước sau. Không bước nào tự bốc thêm số ngẫu nhiên thật. Đây là **nguồn ngẫu nhiên thật duy nhất**.

**Vì sao dùng `SecureRandom`?** Nó lấy độ nhiễu từ hệ điều hành nên không suy ra được seed sau từ các seed trước. Điều này quan trọng vì nếu ai đoán được seed và biết công thức thì tính trước được đề, tức là **lộ đề**. Hệ thống cũng dùng `SecureRandom` cho license key và sinh mật khẩu.

**Seed có bắt buộc khác nhau không?** Code không kiểm tra seed trùng. Xác suất trùng gần như bằng 0 (2⁶⁴ giá trị). Quan trọng hơn là seed **không đoán trước được**. Seed cũng **không phải mã đề**: mã đề là nhãn để gọi tên đề, seed là đầu vào để dựng nội dung đề. Không phụ thuộc giờ, tên ca thi hay người bấm.

#### Từ seed đến bộ sinh số: `Seeds.random(seed)`

Seed không đưa thẳng vào `java.util.Random`. Nó được **trộn một lần** bằng hàm hoàn tất (finalizer) của **SplitMix64** ([Seeds.java](../../pte-api/app/src/main/java/com/pte/assessment/internal/service/assembly/Seeds.java)):

```java
long z = seed + 0x9E3779B97F4A7C15L;
z = (z ^ (z >>> 30)) * 0xBF58476D1CE4E5B9L;
z = (z ^ (z >>> 27)) * 0x94D049BB133111EBL;
return new Random(z ^ (z >>> 31));
```

- **Vì sao phải trộn:** `new Random(1)` và `new Random(2)` cho những giá trị đầu gần giống nhau, nên seed nhỏ liền nhau sẽ ra đề gần giống nhau. Trộn trước thì hai seed khác nhau cho dãy số không liên quan nhau, còn cùng seed vẫn luôn cho cùng dãy.
- `0x9E3779B97F4A7C15` xấp xỉ 2⁶⁴ chia cho tỉ lệ vàng (làm tròn thành số lẻ), giúp các giá trị rải đều. Hai hằng nhân cùng các bước dịch bit 30, 27, 31 tạo **hiệu ứng thác**: đổi 1 bit đầu vào thì khoảng một nửa số bit đầu ra đổi.
- Dấu `>>>` là dịch phải không dấu, `^` là XOR.

**Code không chạy SplitMix64 mỗi lần cần một số mới.** SplitMix64 nguyên bản mỗi lần cộng state với hằng số rồi trộn, nhưng ở đây chỉ dùng phần trộn **một lần** để khởi tạo. Sau đó `java.util.Random` tự giữ trạng thái bên trong và sinh các số tiếp theo bằng thuật toán riêng của nó.

#### `Seeds.random` là hàm nào, ai viết?

`Seeds.random(seed)` là hàm **do team tự viết** (file `Seeds.java`). Tên "random" chỉ là tên hàm. Hàm này **không** tự sinh số ngẫu nhiên. Nó chỉ làm hai việc: trộn seed bằng ba dòng SplitMix64, rồi tạo và trả về một đối tượng `java.util.Random` **có sẵn của Java** để dùng về sau.

| Việc                                                       | Ai làm                                                 |
| ---------------------------------------------------------- | ------------------------------------------------------ |
| Bốc seed thật từ hệ điều hành (Bước 1)                     | Java: `SecureRandom`                                   |
| Trộn seed (ba dòng SplitMix64)                             | **Team viết**, trong `Seeds.random`                    |
| Tính dãy số từ điểm xuất phát đã trộn                      | Java: `java.util.Random` (`nextDouble()`, `nextInt()`) |
| Dùng các số đó để chọn tổ hợp, chia chỉ tiêu CEFR, xáo câu | **Team viết** (planner, roulette, picker)              |

Cách hình dung: Java cung cấp **"máy nhả số"** (`Random`). Team chỉ viết cách **khởi động máy** (`Seeds.random`) để các seed gần nhau không làm máy nhả ra dãy số gần nhau.

**`Seeds.random(seed)` trả về cái máy, không phải một con số.** Mỗi lần gọi `nextDouble()` trên máy là một số kế tiếp trong dãy. Cùng seed thì máy nhả đúng cùng dãy, nên kết quả lặp lại được. Roulette ở B.5 chỉ cần một số `u` nên chỉ lấy số đầu tiên của dãy; xáo danh sách câu thì cần nhiều số nên gọi nhiều lần.

**Ví dụ thật với seed = 1** (chạy bằng bản sao công thức của `Seeds.java` trong một file Java riêng; seed thật luôn là số 64-bit ngẫu nhiên khổng lồ, seed = 1 chỉ để theo dõi từng bước):

| Dòng code                      | Giá trị `z` sau dòng đó |
| ------------------------------ | ----------------------- |
| `seed`                         | `1`                     |
| `z = seed + GOLDEN_GAMMA`      | `-7046029254386353130`  |
| `z = (z ^ (z >>> 30)) * MIX_1` | `-5948977606990341989`  |
| `z = (z ^ (z >>> 27)) * MIX_2` | `-7995527689642047718`  |
| `start = z ^ (z >>> 31)`       | `-7995527694508729151`  |

`new Random(start)` rồi gọi `nextDouble()` ba lần cho 0,924502; 0,114175; 0,745490. Chạy lại bao nhiêu lần cũng ra đúng dãy này.

**Vì sao phải trộn.** So số đầu tiên của `nextDouble()` khi seed nhỏ liền nhau (chạy thật):

| Seed | Không trộn (`new Random(seed)`) | Có trộn (`Seeds.random`) |
| ---- | ------------------------------- | ------------------------ |
| 1    | 0,730878                        | 0,924502                 |
| 2    | 0,731147                        | 0,373781                 |
| 3    | 0,731057                        | 0,464799                 |

Không trộn thì ba seed liền nhau cho số đầu gần như giống nhau (≈ 0,731), tức roulette sẽ rơi vào gần cùng một điểm và các đề gần giống nhau. Có trộn thì ba số rải khắp [0, 1). Còn cùng seed 12345 gọi hai lần cho hai máy riêng thì cả hai nhả đúng cùng dãy 0,984171; 0,078600; 0,594700.

**Chưa kiểm chứng:** cách `java.util.Random` tính từng số bên trong là kiến thức chung về Java, chưa đọc mã nguồn của nó. Chưa biết team viết SplitMix64 từ nguồn nào; các hằng số khớp với dạng chuẩn của thuật toán.

**Không phải chỗ nào cũng trộn.** Cách A (`new Random(seed ^ taskTypeKey.hashCode())`) và lần xáo khi không có CEFR dùng `Random` thô, còn planner cách B và `StratifiedQuestionPicker` dùng `Seeds.random`. Xem mục 4.

#### Kết quả của bước 1

**Một con số `long` tên `seed`**, và chỉ có vậy. Không có object nào được tạo (lớp `Seeds` không bao giờ được khởi tạo). Số này được **truyền như tham số** xuống `generateDeterministic(..., seed, ...)` rồi tới mọi bước cần dùng. Seed chưa được lưu vào đâu cho đến Bước 7.

### Bước 2. Đọc template

Việc này làm trong `ExamGenerationService.generateDeterministic` (dòng 110):

```java
examDefinitionService.findActiveByPublicId(templatePublicId)
        .orElseThrow(TemplateNotActiveException::new);
```

- `templatePublicId` là template mà session đã lưu (`session.getExamDefinitionPublicId()`).
- `findActiveByPublicId` nạp template **kèm các dòng item** rồi chỉ giữ lại nếu trạng thái là `ACTIVE`. Không còn ACTIVE thì ném `TemplateNotActiveException`, không tạo được đề.
- Template được đọc **tại thời điểm tạo đề**. Đề lưu lại tham chiếu `publicId:version` để biết đã dựng từ phiên bản nào.

**Lọc theo kỹ năng của session** (`SkillSelection.resolve(template, selectedSkills)`, chạy ngay sau khi đọc template, không nằm trong `findActiveByPublicId`):

- Session chọn kỹ năng nào thì chỉ dùng các section đó của template.
- Kỹ năng session chọn phải là **tập con** các section mà template có, nếu không sẽ ném `InvalidSkillSelectionException`.
- Session không chọn gì thì lấy **tất cả** section của template.

#### Template chứa những gì

| Trường                                   | Ý nghĩa                                                                                                                  | Dùng ở bước                                                       |
| ---------------------------------------- | ------------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------- |
| `section`, `taskType` (và `taskTypeKey`) | Dạng câu thuộc phần nào, là dạng câu gì. `taskTypeKey` là tên dạng câu, dùng cho cả dạng tự định nghĩa                   | 3, 4, 5, 6                                                        |
| `sequence`                               | Thứ tự của dạng câu trong section                                                                                        | 3                                                                 |
| `minCount`, `maxCount`                   | Đề có ít nhất và nhiều nhất bao nhiêu câu của dạng này                                                                   | 4 (và preflight dùng `maxCount`)                                  |
| `prepSeconds`, `responseSeconds`         | Thời gian chuẩn bị và thời gian trả lời một câu                                                                          | 4 (cách B)                                                        |
| `timeFrame`                              | Khung thời gian cho từng phần và tổng tối đa của cả đề                                                                   | 4 (cách B)                                                        |
| `cefrTargets`                            | Tỉ lệ độ khó CEFR cho cả đề                                                                                              | 6                                                                 |
| `templatePolicy`                         | `STANDARD_PTE` (mặc định) hoặc `CUSTOM`                                                                                  | 3                                                                 |
| `readingSeconds`, `listeningSeconds`     | Thời gian làm bài cả phần Reading, Listening khi thi thật                                                                | Lúc thi, không dùng để chọn số câu                                |
| `scoringMethod` và các trọng số điểm     | Cách chấm và trọng số của từng dạng                                                                                      | Chấm điểm, không dùng khi bốc đề (suy từ tên trường, chưa đọc kỹ) |
| `version`, `status`                      | Phiên bản và trạng thái; chỉ `ACTIVE` mới dùng để tạo đề                                                                 | 2 và bước 7 (lưu `publicId:version`)                              |
| `rubricVersionPublicId`                  | Rubric mà template từng gắn. Đề **không** lấy rubric này mà được gắn rubric đang active tại lúc tạo (xem bước 0, cổng 6) | Bước 0                                                            |

Ngoài ra template còn có `pearsonStandard` và `standardDeviations` (cho biết template có còn "chuẩn Pearson" không và lệch ở đâu). Tôi chưa kiểm tra xem bước bốc đề có đọc hai trường này không.

**`templatePolicy`.** Có hai giá trị: `STANDARD_PTE` và `CUSTOM`. Template của nền tảng không được là `CUSTOM`. Khi **sinh đề**, policy chỉ quyết định một việc: template **không** phải `CUSTOM` thì hệ thống thêm một câu Personal Introduction vào đầu phần Speaking (bước 3). Policy còn ảnh hưởng việc kiểm tra khi lưu và kích hoạt template (nới lỏng cho bản nháp `CUSTOM`); phần này tôi chưa đọc kỹ. Template host tạo mới (`HostExamTemplateService.newDraft`) đều được đặt `CUSTOM`, nên **đề sinh từ template host không có Personal Introduction**. Điều này suy từ code, chưa thử trên đề thật.

**Tỉ lệ CEFR có thể đến từ hai nơi.** Template có `cefrTargets`, nhưng **session cũng có thể có tỉ lệ riêng**. Nếu tỉ lệ của session không rỗng thì nó **thay hẳn** tỉ lệ của template (`ExamBlueprintAssembler`, dòng 111); rỗng thì dùng của template. Cả hai đều rỗng thì không có tỉ lệ CEFR, bước 6 sẽ xáo đơn giản.

**Những số này do ai đặt?** Là **cài đặt của template**, không tính ra từ câu hỏi. Template chuẩn của nền tảng được nạp bằng migration ([V24](../../pte-api/app/src/main/resources/db/migration/V24__correct_standard_exam_template.sql) cho số câu và giây, [V25](../../pte-api/app/src/main/resources/db/migration/V25__exam_time_frame.sql) cho khung thời gian). Host có thể tạo template riêng từ bản chuẩn, nhưng số câu phải nằm **trong khoảng của bản gốc** thì mới còn được gọi là "Pearson standard".

**Template chỉ quyết định khoảng, không quyết định số câu cuối.** Ví dụ Fill in the Blanks Dropdown được phép 5 đến 6 câu; lần này lấy 5 hay 6 là do thuật toán (bước 4) chọn. Nếu `minCount = maxCount` (ví dụ Write Essay 1 đến 1) thì số câu cố định, không có gì để chọn.

Số thật của template chuẩn (đã tra trong DB đang chạy: `PTE_Score_Template` phiên bản 5, ACTIVE, khớp migration V25):

| Phần               | Khung thời gian                     | Đối chiếu trang format của Pearson   |
| ------------------ | ----------------------------------- | ------------------------------------ |
| Speaking & Writing | 4560 đến 5040 giây (76 đến 84 phút) | Khớp (76–84 phút)                    |
| Reading            | 1380 đến 1800 giây (23 đến 30 phút) | Lệch 1 phút (Pearson ghi 22–30 phút) |
| Listening          | 1860 đến 2340 giây (31 đến 39 phút) | Khớp (31–39 phút)                    |
| Tổng cả đề tối đa  | 8100 giây (135 phút)                | Pearson ghi khoảng 2 giờ, không khớp |

Pearson có hai bộ số không thống nhất (trang format mới và PDF cũ 54–67, 29–30, 30–43 phút). Bảng trên so với trang mới. Số **câu và giây mỗi câu** thì comment trong test của code ghi nguồn là bảng "APEUni V5", một tài liệu luyện thi bên thứ ba, không phải của Pearson; phần này chưa đối chiếu được với Pearson.

Ngoài khung, template còn có `reading_seconds` = 2220 giây và `listening_seconds` = 2790 giây (migration V66: tổng thời gian các dạng ở mức số câu tối đa). Đây là thời gian cả phần khi thi thật và **lớn hơn mép trên của khung** (Reading 37 phút so với 30 phút). Hai thứ này được dùng cho hai việc khác nhau: khung để chọn số câu, `reading_seconds` và `listening_seconds` để đặt thời gian làm bài.

#### Kết quả của bước 2

Ba thứ được đưa sang Bước 3:

| Thứ                | Là gì                                                                                                 |
| ------------------ | ----------------------------------------------------------------------------------------------------- |
| `template`         | Template đang ACTIVE (`ExamDefinitionResponse`) với các dòng dạng câu, min–max, giây, khung thời gian |
| `selectedSections` | Tập kỹ năng được thi (`Set<PteSection>`); không chọn gì thì là tất cả kỹ năng của template            |
| CEFR hiệu lực      | Tỉ lệ CEFR của **session** nếu có (thay thế hoàn toàn), không thì của template                        |

Template không ACTIVE thì ném `TemplateNotActiveException`; chọn kỹ năng ngoài template thì ném `InvalidSkillSelectionException`.

### Bước 3. Dựng danh sách yêu cầu

Hàm `buildRequirements` ([ExamBlueprintAssembler](../../pte-api/app/src/main/java/com/pte/assessment/internal/service/ExamBlueprintAssembler.java), dòng 147) biến template thành một **danh sách phẳng** trong bộ nhớ. Mỗi dòng là một `Requirement` gồm năm trường:

| Trường                 | Ý nghĩa                                                                                                       |
| ---------------------- | ------------------------------------------------------------------------------------------------------------- |
| `taskTypeKey`          | Tên dạng câu, vd `READ_ALOUD` (lấy từ `taskTypeKey` của item, không có thì lấy `taskType`, rồi chuẩn hoá tên) |
| `standardTaskType`     | Kiểu chuẩn của hệ thống (`PteTaskType`); là `null` nếu dạng câu do host tự định nghĩa                         |
| `section`              | Phần của đề: SPEAKING, WRITING, READING hoặc LISTENING                                                        |
| `minCount`, `maxCount` | Số câu tối thiểu và tối đa lấy từ template                                                                    |

Ví dụ một dòng: `(READ_ALOUD, READ_ALOUD, SPEAKING, 6, 7)`.

#### Cách sắp xếp thứ tự

1. **Theo section.** Code duyệt `EXAM_SECTION_ORDER` ([AssessmentConstants](../../pte-api/app/src/main/java/com/pte/assessment/internal/constant/AssessmentConstants.java)) theo thứ tự **SPEAKING, WRITING, READING, LISTENING** (comment trong code: Part 1 gộp Speaking và Writing, rồi đến Reading và Listening). Section nào session không chọn thì bỏ qua. Section có chọn mà template không có dòng nào thì không sinh yêu cầu nào.
2. **Trong mỗi section, theo `sequence` của template**, sắp tăng dần. `sequence` là số thứ tự của dòng trong **template**, không liên quan đến session. Hai dòng cùng `sequence` giữ nguyên thứ tự gặp trong template (sắp xếp ổn định); thứ tự các dòng khi lấy từ DB tôi chưa kiểm tra.
3. **Ngoại lệ ở Listening.** `SUMMARIZE_SPOKEN_TEXT` trong Listening **luôn đứng đầu** phần Listening, bất kể template đánh `sequence` bao nhiêu. Cách làm ([TemplateTaskOrder](../../pte-api/app/src/main/java/com/pte/assessment/internal/service/TemplateTaskOrder.java)): với đúng dạng này ở Listening, hàm trả về `Integer.MIN_VALUE` thay cho `sequence` thật, nên khi sắp tăng dần nó tự lên đầu. Với template chuẩn, dạng này có `sequence` 15 còn các dạng Listening khác 16 đến 22, nên kết quả trùng thứ tự có sẵn; ngoại lệ chỉ phát huy khi template tùy chỉnh đánh số khác.

#### Personal Introduction

Nếu section là SPEAKING **và** template không phải `CUSTOM`, code thêm một dòng `PERSONAL_INTRODUCTION` với `min = max = 1` ở **đầu** phần Speaking, trước các dòng của template. Dòng này không có trong template nên không tham gia cân thời gian. Template host tạo mới đều là `CUSTOM` (xem bước 2) nên đề từ template host không có dòng này.

#### Ví dụ (template chuẩn, chọn đủ bốn kỹ năng)

```text
SPEAKING:  PERSONAL_INTRODUCTION 1-1, READ_ALOUD 6-7, REPEAT_SENTENCE 10-12, DESCRIBE_IMAGE 5-6, ...
WRITING:   SUMMARIZE_WRITTEN_TEXT 2-2, WRITE_ESSAY 1-1
READING:   FILL_IN_THE_BLANKS_DROPDOWN 5-6, MC_READING_MULTIPLE 2-3, ...
LISTENING: SUMMARIZE_SPOKEN_TEXT 1-1, MC_LISTENING_MULTIPLE 2-3, ...
```

Tên dạng câu và số câu lấy từ migration V24 (đã đối chiếu DB ở bước 2); danh sách ở trên là rút gọn, không đầy đủ.

**Thứ tự của danh sách này chính là thứ tự câu trong đề.** Các bước sau chỉ quyết định bao nhiêu câu và là câu nào, không đổi thứ tự.

> Lưu ý: danh sách này **không** được truyền vào `CountSelector`. `CountSelector` tự dựng danh sách riêng từ `template.items()` (có giây/câu, không có Personal Introduction). Hai danh sách chỉ gặp nhau ở cuối bước 4, khi số câu được điền vào các dòng của bước 3.

#### Kết quả của bước 3

**Một danh sách `Requirement` có thứ tự**, mỗi dòng là `(taskTypeKey, standardTaskType, section, minCount, maxCount)`. Thứ tự dòng là thứ tự câu trong đề: Speaking, Writing, Reading, Listening; Personal Introduction (1–1) đứng đầu Speaking nếu template không phải CUSTOM. Chưa có con số cụ thể nào: mỗi dòng vẫn là một khoảng min–max.

### Bước 4. Quyết định mỗi dạng lấy bao nhiêu câu (dùng seed)

**Mục đích.** Bước 3 mới chỉ có **khoảng** `min` đến `max` cho từng dòng (ví dụ Dropdown được 5 đến 6 câu). Bước 4 chọn **một số cụ thể n** cho mỗi dòng (5 hay 6). Đây là chỗ đầu tiên dùng seed.

**Thuật ngữ dùng trong bước này**

| Thuật ngữ    | Nghĩa                                                                                            |
| ------------ | ------------------------------------------------------------------------------------------------ |
| **Phần**     | Một trong ba phần của đề: Speaking & Writing (chung một phần), Reading, Listening                |
| **Khung**    | Khoảng thời gian cho phép của một phần, tính bằng giây (vd Reading 1380 đến 1800 giây)           |
| **Tổ hợp**   | Một bộ số câu của tất cả các dạng trong một phần (vd Dropdown 5, MC Multiple 2, Re-order 2, ...) |
| **Trọng số** | Điểm ưu tiên của một tổ hợp: tổ hợp càng gần giữa khung điểm càng cao                            |
| **Roulette** | Cách bốc ngẫu nhiên mà xác suất tỉ lệ với trọng số                                               |

**Ai làm việc gì.** Hai thành phần cùng tham gia, dễ nhầm:

| Thành phần               | Việc                                                                                                                                                                                         |
| ------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `CountSelector`          | Chỉ **quyết định** có dùng kế hoạch cách B hay không, và chạy `BalancedCountPlanner` nếu có. Nó tự dựng danh sách riêng từ `template.items()` (có giây/câu), không nhận danh sách của bước 3 |
| `ExamBlueprintAssembler` | Nhận kết quả rồi điền số câu n vào **từng dòng của danh sách bước 3**. Nếu không có kế hoạch thì chính nó chạy **cách A** cho từng dòng bằng hàm `roll()` (dòng 108)                         |

Dù dùng cách nào, kết quả cùng một dạng: **số câu n cho từng dòng**. Với cách B, dòng nào không có trong kế hoạch (như Personal Introduction) lấy `minCount`, tức 1.

#### Chọn cách nào

| Điều kiện (kiểm trong `CountSelector.select`)                                  | Cách                                  |
| ------------------------------------------------------------------------------ | ------------------------------------- |
| Template **có khung thời gian** (`timeFrame`) và session chọn **đủ 4 kỹ năng** | **Cách B**: cân theo khung thời gian  |
| Các trường hợp còn lại (không có khung, hoặc chỉ thi một số kỹ năng)           | **Cách A**: random đơn giản           |
| Cách B chạy nhưng không lập được kế hoạch                                      | Quay về **Cách A**, **không báo lỗi** |

Chỉ dùng cách B khi đủ 4 kỹ năng vì khung thời gian mô tả **cả một phần** của đề (ví dụ cả Reading), nên vô nghĩa khi đề chỉ có một kỹ năng.

Cách B không lập được kế hoạch khi: có một phần không có tổ hợp nào lọt khung, hoặc tích số tổ hợp vượt 5.000.000. Khi đó `CountSelector` trả về lý do dạng `TIME_FRAME_INFEASIBLE:<tên phần>` và `isPlanned()` là false, lý do chỉ ghi vào báo cáo của đề.

#### Cách A: random đơn giản

Chạy cho **từng dòng** của danh sách bước 3 (kể cả Personal Introduction), trong `ExamBlueprintAssembler.roll`:

```java
n = (min == max) ? min
                 : min + new Random(seed ^ taskTypeKey.hashCode()).nextInt(max - min + 1);
```

- `min == max` thì số câu cố định, không có gì để chọn (vd Write Essay 1 đến 1, Personal Introduction 1 đến 1).
- `nextInt(k)` trả số nguyên từ 0 đến k − 1, nên `n` rơi đều trong [min, max].
- `taskTypeKey.hashCode()` biến tên dạng câu (chuỗi) thành một số cố định. XOR (`^`) với seed làm **mỗi dạng câu có một dãy số riêng**, không dùng chung dãy với dạng khác.
- Ví dụ (số giả định): một dạng cho 6–9 câu, `nextInt(4)` ra 2 thì n = 6 + 2 = **8 câu**.
- Nhược điểm: các dạng được chọn **độc lập** nên tổng thời gian cả phần có thể lệch khung. Ví dụ với Reading của template chuẩn, trung bình mỗi dạng ở giữa khoảng: 5,5×120 + 2,5×90 + 2,5×120 + 4,5×120 + 2,5×90 = **1950 giây**, vượt mép trên của khung (1800) khoảng 150 giây (tính tay, chưa chạy). Đây là lý do có cách B.
- Cách A dùng `Random` thô, không qua `Seeds.random` (xem mục 4).

#### Cách B: cân theo khung thời gian

**Ý tưởng.** Thay vì để mỗi dạng tự random, hệ thống chọn **cả bộ số câu của một phần cùng lúc**, chỉ trong những bộ có tổng thời gian lọt khung. Sau đó random trong các bộ đó, ưu tiên bộ gần giữa khung.

Nó gồm năm bước nhỏ.

**B.1. Tính thời gian một câu** ([CountSelector.toSlot](../../pte-api/app/src/main/java/com/pte/assessment/internal/service/assembly/CountSelector.java))

```text
giây/câu = prepSeconds + responseSeconds + stimulusSeconds
```

- `prepSeconds`, `responseSeconds` lấy từ template.
- `stimulusSeconds` là thời gian phát audio trước khi bắt đầu tính giờ (Repeat Sentence, câu Listening). Nó được **tính từ kho câu hỏi**: lấy độ dài audio của các câu thuộc dạng đó, rồi lấy **trung vị**; chưa đo được thì dùng giá trị ước lượng của dạng câu. Mỗi dạng câu nhận **một con số chung**, không phải số riêng từng câu.

**B.2. Chia nhóm và liệt kê tổ hợp hợp lệ.** Các dạng câu được gom vào ba phần: Speaking & Writing (chung một phần), Reading, Listening. Với mỗi phần, code **duyệt hết mọi bộ số câu** `(n₁, n₂, ...)` với `minᵢ ≤ nᵢ ≤ maxᵢ`, tính tổng thời gian, và giữ bộ nào có tổng nằm trong khung (tính cả mép). Nhánh nào chắc chắn không thể vào khung thì bỏ sớm để đỡ tốn công.

Bước này **không có random**, chỉ duyệt và lọc. Nó không đụng kho câu hỏi theo nghĩa chọn câu, và không cần host nhập gì.

**B.3. Chấm trọng số cho từng tổ hợp** ([PartCombos.weightOf](../../pte-api/app/src/main/java/com/pte/assessment/internal/service/assembly/PartCombos.java))

```text
tổng      = Σ (số câu của dạng × giây/câu của dạng)       (tổng thời gian của tổ hợp)
giữa khung = (min + max) / 2
nửa rộng   = (max − min) / 2
d          = (tổng − giữa khung) / nửa rộng               d = 0 ở giữa, ±1 ở mép
weight     = exp(−2 × d²) / (số tổ hợp có cùng tổng)
```

Cách đọc:

- `d` đo tổ hợp lệch giữa khung bao xa, trên thang cố định: giữa là 0, mép luôn là ±1. Chia cho nửa độ rộng của chính khung đó để khung rộng hay hẹp đều có cùng mức "ưu tiên về giữa".
- `exp(−2d²)` đổi độ lệch thành điểm: giữa khung điểm 1, mép khung điểm ≈ 0,135.
- Chia cho số tổ hợp cùng tổng để mỗi **mức thời lượng** có cơ hội tỉ lệ với điểm của nó, không bị thổi phồng chỉ vì có nhiều cách đạt tới. (Comment trong code nói rõ: nếu không chia thì các tổng ở đầu ngắn của khung, vốn có nhiều cách, sẽ lấn át các tổng gần giữa.)

**Vì sao chọn công thức này?** (Căn cứ: [báo cáo lắp đề](../reports/261103-exam-assembly-time-cefr-report.md), mục 2 và 5.2.)

_Yêu cầu đầu vào, có nguồn Pearson._ Score Guide mục 7 (mã P3 trong báo cáo) nói các đề được cân bằng độ dài và "no test taker will get the maximum or minimum times". Pearson không công bố thuật toán, nên team mô phỏng hành vi đó thành ba yêu cầu: tổng thời gian mỗi phần nằm trong khung, tránh cực trị, và **ưu tiên gần giữa khung**. Công thức B.3 sinh ra để đáp ứng yêu cầu thứ ba.

_Mỗi phần của công thức làm gì:_

1. **`d = (tổng − giữa khung) / nửa rộng`** đo tổ hợp lệch giữa khung bao xa. Chia cho nửa rộng để khung rộng hay hẹp đều có cùng mức ưu tiên về giữa. Ba phần có độ rộng khác nhau (Speaking & Writing 480 giây, Reading 420, Listening 480).
2. **`exp(−2·d²)`** là đường cong hình chuông. Giữa khung điểm 1, mép khung điểm ≈ 0,135, nên tổ hợp ở mép vẫn có thể được chọn nhưng ít khả năng hơn khoảng 7 lần. Đây là ưu tiên **mềm**. Một dạng khác như đường tam giác `1 − |d|` sẽ cho điểm 0 ở mép, tức loại hẳn các tổ hợp mép.
3. **Chia cho số tổ hợp cùng tổng** là phần duy nhất có bằng chứng thực nghiệm. Báo cáo ghi đây là bước "bắt buộc": trước khi sửa, Speaking & Writing gần như luôn rơi vào 76,2 phút vì có quá nhiều tổ hợp ở đầu ngắn của khung, lấn át vài tổ hợp ở giữa.

_Ví dụ minh hoạ phép chia, dùng Reading chuẩn_ (tính tay; kết quả có phép chia khớp lần chạy 20.000 seed ở trên):

| Mức thời lượng | Số tổ hợp | Điểm `exp(−2d²)` | Xác suất **có** chia | Xác suất **không** chia |
| -------------- | --------- | ---------------- | -------------------- | ----------------------- |
| 1680 giây      | 1         | 0,69             | 65,4%                | 44,4%                   |
| 1770 giây      | 2         | 0,23             | 21,8%                | 29,6%                   |
| 1800 giây      | 3         | 0,135            | 12,8%                | 26,0%                   |

Không chia thì mức 1800 giây (nhiều tổ hợp nhất) bị thổi phồng từ 12,8% lên 26%. Có chia thì xác suất của **mỗi mức thời lượng** tỉ lệ đúng với điểm chuông của nó, bất kể có bao nhiêu cách đạt tới mức đó. Ở ví dụ này tổ hợp đông nằm ở đầu dài của khung, ngược với hiện tượng báo cáo quan sát ở Speaking & Writing (đầu ngắn), nhưng nguyên lý bị lệch giống nhau.

_Phần là lựa chọn thiết kế, chưa có lý giải chính thức:_

- **Vì sao hình chuông (Gauss) mà không phải dạng khác:** báo cáo không nói. Lý do hợp lý là nó đơn giản (một dòng), luôn dương trong khung và mượt; đây là suy luận, không phải lý do team ghi lại.
- **Vì sao `k = 2`:** không có lý giải trong code hay báo cáo. `k` là núm tinh chỉnh: `k` lớn thì dồn mạnh về giữa (`k = 8` cho điểm mép ≈ 0,0003, gần như luôn ra giữa khung); `k` nhỏ thì phẳng (`k = 0,5` cho điểm mép ≈ 0,61, gần như không ưu tiên giữa). `k = 2` là mức trung gian, chưa có dữ liệu thật để chứng minh là giá trị tốt nhất.
- **Nhân ba trọng số:** coi ba phần độc lập.

_Cách trả lời khi hội đồng hỏi "sao chọn công thức này?":_ Pearson chỉ yêu cầu đề cân bằng và không ai ra cực trị. Nhóm cần một hàm ưu tiên mềm về giữa khung nên dùng đường chuông Gauss chuẩn hoá theo nửa rộng khung. Hệ số `k` là tham số tinh chỉnh, nhóm chọn 2 và chưa hiệu chuẩn bằng dữ liệu thật. Phép chia cho số tổ hợp cùng tổng là chỗ nhóm sửa sau khi quan sát lỗi thực tế.

**B.4. Ghép ba phần** ([JointSearch](../../pte-api/app/src/main/java/com/pte/assessment/internal/service/assembly/JointSearch.java))

Một cách ghép là chọn **một tổ hợp từ mỗi phần**. Với mỗi cách ghép:

- tổng thời gian = cộng ba tổng;
- trọng số = **nhân** ba trọng số.

Rồi lọc:

1. Chỉ giữ cách ghép có tổng thời gian cả đề **không vượt** `totalMaxSeconds` (trần mềm: không cách nào thoả thì bỏ trần).
2. Cách ghép mà **cả ba phần đều ở mức toàn min** (hoặc cả ba đều toàn max) bị gán trọng số 0, nếu còn lựa chọn khác. Luật này áp dụng cho **cả đề**, không áp dụng riêng từng phần.

**B.5. Bốc một cách ghép (roulette)**

```java
target = Seeds.random(seed).nextDouble() * totalWeight;
// duyệt các cách ghép theo thứ tự cố định, cộng dồn trọng số;
// cách nào làm tổng cộng dồn >= target thì chọn
```

Hình dung một thanh dài bằng tổng trọng số, chia thành các đoạn dài tỉ lệ với trọng số của từng cách ghép. Seed quyết định điểm rơi, điểm rơi vào đoạn nào thì chọn cách ghép đó. `nextDouble()` chỉ được gọi **một lần** cho cả quyết định số câu của cả đề. Cùng seed thì cùng điểm rơi, nên ra cùng kết quả.

##### Ví dụ nhỏ để hiểu (khung là số giả định)

Hai dạng Reading thật: Fill in the Blanks Dropdown (5–6 câu, 120 giây/câu) và Re-order Paragraphs (2–3 câu, 120 giây/câu). Giả sử khung chỉ là **900 đến 1000 giây**.

| Dropdown | Re-order | Tổng | Lọt khung?       |
| -------- | -------- | ---- | ---------------- |
| 5        | 2        | 840  | Không (thấp quá) |
| 5        | 3        | 960  | Có               |
| 6        | 2        | 960  | Có               |
| 6        | 3        | 1080 | Không (cao quá)  |

Còn hai tổ hợp cùng tổng 960 giây, trọng số bằng nhau, nên mỗi tổ hợp 50%. Seed chọn một trong hai bằng roulette (B.5), theo ba bước dưới đây.

(Ba phần (a), (b), (c) dưới đây là các việc nhỏ **bên trong B.3 và B.5** của Bước 4, không phải các Bước 1, 2, 3 chính của tài liệu.)

**(a) Chấm trọng số hai tổ hợp.** Khung 900 đến 1000, giữa khung 950, nửa rộng 50. Cả hai tổ hợp có tổng 960 giây nên có cùng độ lệch:

```text
d      = (960 − 950) / 50 = 0,2
điểm   = exp(−2 × 0,2²) = exp(−0,08) ≈ 0,923
trọng số mỗi tổ hợp = 0,923 / 2 (có 2 tổ hợp cùng tổng) ≈ 0,462
tổng trọng số W      ≈ 0,923
```

**(b) Lấy một số `u` từ seed của Bước 1.** `seed` ở đây **chính là seed đã bốc một lần ở Bước 1**, không có seed mới nào được bốc. `Seeds.random(seed)` biến seed đó thành một bộ sinh số (đã trộn SplitMix64, xem Bước 1), rồi `.nextDouble()` đọc **số đầu tiên** trong dãy do bộ sinh đó tạo ra: một số `u` trong khoảng [0, 1). Đây là phép tính cố định chứ không phải ngẫu nhiên thật mới, nên cùng seed thì `u` luôn giống nhau. Nhân với tổng trọng số được `target = u × 0,923`.

**(c) Cộng dồn theo thứ tự cố định.** Thứ tự là thứ tự `PartCombos` liệt kê: Dropdown tăng dần từ min lên max, trong mỗi giá trị Dropdown thì Re-order tăng dần. Với ví dụ này thứ tự là (5, 3) rồi (6, 2).

| Tổ hợp | Trọng số | Cộng dồn |
| ------ | -------- | -------- |
| (5, 3) | 0,462    | 0,462    |
| (6, 2) | 0,462    | 0,923    |

Vòng lặp dừng ở tổ hợp đầu tiên có **cộng dồn ≥ target**:

- `target ≤ 0,462` (tức `u ≤ 0,5`) thì chọn **Dropdown 5, Re-order 3**.
- `target > 0,462` (tức `u > 0,5`) thì chọn **Dropdown 6, Re-order 2**.

Hai trọng số bằng nhau nên mỗi bên có xác suất 50%. Ví dụ `u = 0,31` thì `target ≈ 0,286`, rơi vào tổ hợp đầu nên ra (5, 3). Ví dụ `u = 0,77` thì `target ≈ 0,711`, vượt 0,462 nên ra (6, 2) (hai giá trị `u` này là số giả định để minh hoạ).

**Hình dung:** một thanh dài bằng tổng trọng số, chia thành hai đoạn bằng nhau. Seed cho điểm rơi, rơi vào đoạn nào thì chọn tổ hợp đó. Nếu trọng số khác nhau thì đoạn dài hơn có nhiều khả năng được chọn hơn.

**Hai lưu ý:**

- Ví dụ này chỉ có **một phần** để dễ hiểu. Trong code thật, roulette chạy trên **các cách ghép của cả ba phần**, nên chỉ có **một** lần gọi `nextDouble()` cho cả đề, không phải một lần cho mỗi phần.
- Nếu vì lỗi làm tròn mà cộng dồn không bao giờ chạm `target`, code lấy tổ hợp cuối cùng có trọng số dương (`lastPositive`). Đây là lưới an toàn, không phải trường hợp thường gặp.

Các con số trong ví dụ này là tính tay, chưa chạy riêng cho ví dụ. Thứ tự duyệt (5, 3) trước (6, 2) suy từ vòng lặp `for (count = min; count <= max; ...)` ở `PartCombos` dòng 53, chưa chạy thử.

##### Ví dụ tính từng bước, ghi rõ mỗi số từ đâu ra

Dùng lại đề bài ở trên: Dropdown 5–6 câu, Re-order 2–3 câu, cùng 120 giây mỗi câu, khung **900 đến 1000 giây**. Gọi `a` là số câu Dropdown, `b` là số câu Re-order.

**Bước 1. Liệt kê mọi cách chọn `(a, b)`.**

- `a` có 2 giá trị (5 hoặc 6), `b` có 2 giá trị (2 hoặc 3), nên có 2 × 2 = **4** cách.
- Mỗi cách tốn `(a + b) × 120` giây vì mọi câu đều 120 giây:

| (a, b) | Phép tính               | Tổng giây |
| ------ | ----------------------- | --------- |
| (5, 2) | (5 + 2) × 120 = 7 × 120 | 840       |
| (5, 3) | (5 + 3) × 120 = 8 × 120 | 960       |
| (6, 2) | (6 + 2) × 120 = 8 × 120 | 960       |
| (6, 3) | (6 + 3) × 120 = 9 × 120 | 1080      |

**Bước 2. Loại các cách nằm ngoài khung 900–1000.**

- 840 < 900 nên loại (5, 2).
- 1080 > 1000 nên loại (6, 3).
- Còn **(5, 3)** và **(6, 2)**, cùng tổng 960.

**Bước 3. Vì sao không để mỗi dạng tự tung đồng xu (cách A).**

- Dropdown chọn 5 hoặc 6, xác suất mỗi giá trị là 1/2. Re-order chọn 2 hoặc 3, xác suất mỗi giá trị là 1/2.
- Hai lần chọn độc lập nên mỗi cách trong 4 cách có xác suất 1/2 × 1/2 = **1/4 = 25%**.
- Hai cách nằm ngoài khung là (5, 2) và (6, 3), tổng xác suất 25% + 25% = **50%**. Cứ hai đề thì một đề lệch khung. Cách B chỉ bốc trong hai cách đã lọt khung nên không có chuyện này.

**Bước 4. Chấm trọng số cho (5, 3) và (6, 2).** Công thức: `trọng số = exp(−2 × d²) / (số tổ hợp cùng tổng)`.

1. Giữa khung = (900 + 1000) / 2 = **950**.
2. Nửa rộng = (1000 − 900) / 2 = **50**.
3. Độ lệch `d = (tổng − giữa khung) / nửa rộng = (960 − 950) / 50 = 10 / 50 = 0,2`.
4. `d² = 0,2 × 0,2 = 0,04`.
5. `2 × d² = 2 × 0,04 = 0,08`.
6. `exp(−0,08)`: dùng khai triển `exp(x) ≈ 1 + x + x²/2 + x³/6` với `x = −0,08`: 1 − 0,08 + 0,0032 − 0,0000853 ≈ **0,9231**.
7. Số tổ hợp cùng tổng 960 là **2** (cả (5, 3) và (6, 2)).
8. Trọng số mỗi tổ hợp = 0,9231 / 2 = **0,4616**.
9. Tổng trọng số `W` = 0,4616 + 0,4616 = **0,9231**.

**Bước 5. Lấy số `u` từ seed.** `u` là số đầu tiên của `Seeds.random(seed).nextDouble()` (xem Bước 1 của tài liệu để biết hàm này chạy thế nào). Hai ví dụ, số `u` lấy từ lần chạy thật công thức `Seeds.random` (seed = 1 và seed = 2 chỉ để minh hoạ, seed thật là số 64-bit rất lớn):

| Seed | `u` (số đầu tiên) |
| ---- | ----------------- |
| 1    | 0,924502          |
| 2    | 0,373781          |

**Bước 6. Đổi `u` thành `target`.** `target = u × W`.

- Seed 1: 0,924502 × 0,9231 = 0,83079 + 0,018462 + 0,004156 ≈ **0,8534**. (Tính 0,9231 × 0,9 = 0,83079; 0,9231 × 0,02 = 0,018462; 0,9231 × 0,004502 ≈ 0,004156.)
- Seed 2: 0,373781 × 0,9231 = 0,27693 + 0,064617 + 0,003490 ≈ **0,3450**. (Tính 0,9231 × 0,3 = 0,27693; 0,9231 × 0,07 = 0,064617; 0,9231 × 0,003781 ≈ 0,00349.)

**Bước 7. Cộng dồn theo thứ tự (5, 3) rồi (6, 2) và dừng ở cộng dồn đầu tiên ≥ target.**

| Thứ tự | Tổ hợp | Trọng số | Cộng dồn                 |
| ------ | ------ | -------- | ------------------------ |
| 1      | (5, 3) | 0,4616   | 0,4616                   |
| 2      | (6, 2) | 0,4616   | 0,4616 + 0,4616 = 0,9231 |

- **Seed 1**, `target = 0,8534`. Tổ hợp 1: 0,4616 ≥ 0,8534? **Không**, đi tiếp. Tổ hợp 2: 0,9231 ≥ 0,8534? **Có**, dừng, chọn **(6, 2)**.
- **Seed 2**, `target = 0,3450`. Tổ hợp 1: 0,4616 ≥ 0,3450? **Có**, dừng, chọn **(5, 3)**.

**Bước 8. Đọc kết quả và kiểm tra lại.**

| Seed | Chọn   | Dropdown | Re-order | Tổng giây kiểm lại  | Trong khung 900–1000? |
| ---- | ------ | -------- | -------- | ------------------- | --------------------- |
| 1    | (6, 2) | 6 câu    | 2 câu    | (6 + 2) × 120 = 960 | Có                    |
| 2    | (5, 3) | 5 câu    | 3 câu    | (5 + 3) × 120 = 960 | Có                    |

Đây chính là "Kết quả của bước 4": Dropdown mỗi đề có **một số cố định** thay vì khoảng 5–6, Re-order cũng vậy. Chạy lại cùng seed thì `u`, `target` và kết quả không đổi.

_Ghi chú kiểm chứng:_ các phép tính ở Bước 1 đến 8 là tính tay, chưa chạy riêng cho ví dụ này. Hai giá trị `u` (0,924502 và 0,373781) lấy từ lần chạy thật bản sao công thức `Seeds.random`, không phải từ chính lớp `Seeds` của dự án. Thứ tự duyệt (5, 3) trước (6, 2) suy từ vòng lặp `PartCombos`, chưa chạy thử. Ví dụ chỉ có một phần; trong code thật trọng số của cả ba phần được nhân lại.

##### Ví dụ với số thật: phần Reading của template chuẩn

Khung Reading **1380 đến 1800 giây** (giữa khung 1590, nửa rộng 210). Năm dạng câu Reading (đã tra trong DB: cả năm dạng đều thuộc section READING, số câu và giây khớp migration V24; Reading không có audio nên `stimulusSeconds` coi bằng 0):

| Dạng câu                         | Số câu | Giây/câu |
| -------------------------------- | ------ | -------- |
| FILL_IN_THE_BLANKS_DROPDOWN      | 5–6    | 120      |
| MC_READING_MULTIPLE              | 2–3    | 90       |
| RE_ORDER_PARAGRAPHS              | 2–3    | 120      |
| FILL_IN_THE_BLANKS_DRAG_AND_DROP | 4–5    | 120      |
| MC_READING_SINGLE                | 2–3    | 90       |

- Toàn số câu tối thiểu: 5×120 + 2×90 + 2×120 + 4×120 + 2×90 = **1680 giây (28 phút)**.
- Toàn số câu tối đa: 6×120 + 3×90 + 3×120 + 5×120 + 3×90 = **2220 giây (37 phút)**, vượt khung 7 phút. Đây là lý do cần cách B.
- Mức thấp nhất đã là 1680, còn được thêm tối đa 1800 − 1680 = 120 giây. Thêm một câu vào dạng 120 giây tốn 120, thêm vào dạng 90 giây tốn 90, thêm hai dạng cùng lúc (≥ 180) thì vượt. Nên chỉ còn **6 tổ hợp**:

| Tổ hợp                   | Tổng | `exp(−2d²)` | Số tổ hợp cùng tổng | Trọng số mỗi tổ hợp | Xác suất mỗi tổ hợp |
| ------------------------ | ---- | ----------- | ------------------- | ------------------- | ------------------- |
| Toàn tối thiểu           | 1680 | 0,69        | 1                   | 0,69                | **65,5%**           |
| Thêm 1 câu MC Multiple   | 1770 | 0,23        | 2                   | 0,115               | **10,9%**           |
| Thêm 1 câu MC Single     | 1770 | 0,23        | 2                   | 0,115               | **10,9%**           |
| Thêm 1 câu Dropdown      | 1800 | 0,135       | 3                   | 0,045               | **4,3%**            |
| Thêm 1 câu Re-order      | 1800 | 0,135       | 3                   | 0,045               | **4,3%**            |
| Thêm 1 câu Drag and Drop | 1800 | 0,135       | 3                   | 0,045               | **4,3%**            |

Đây là xác suất **riêng phần Reading**. Khi ghép cả ba phần, trọng số được nhân lại và luật "tránh cả ba phần cùng ở mức toàn min" áp dụng cho cả đề, nên con số thực tế của cả đề sẽ lệch nhẹ.

**Đã chạy code thật để kiểm tra.** Chạy `PartCombos` và `BalancedCountPlanner` thật (bằng một test tạm, đã xoá) trên đúng dữ liệu Reading ở trên và template chuẩn đầy đủ:

- `PartCombos` cho đúng **6 tổ hợp** với trọng số 0,6926 / 0,1150 / 0,0451, xác suất 65,46% / 10,87% / 4,26%, trùng phép tính tay ở bảng trên.
- Chạy planner đầy đủ (cả ba phần) với 20.000 seed liên tiếp, tổng thời gian Reading rơi vào: 1680 giây **65,94%**, 1770 giây **21,68%** (hai tổ hợp, mỗi tổ hợp 10,87% nên gộp 21,74% theo lý thuyết), 1800 giây **12,39%** (ba tổ hợp, 12,78% theo lý thuyết). Độ lệch so với lý thuyết là 0,48; 0,06 và 0,39 điểm phần trăm. Với 20.000 lần chạy, sai số chuẩn của một tỉ lệ cỡ 0,34; 0,29 và 0,24 điểm phần trăm (tính tay), nên cả ba độ lệch đều nhỏ hơn 2 lần sai số chuẩn và **có thể chỉ là nhiễu lấy mẫu**. Trần tổng thời gian và luật tránh toàn min hoặc toàn max của cả đề cũng có thể tác động nhẹ, nhưng lần chạy này **chưa đủ căn cứ** để kết luận.
- Test có sẵn `BalancedCountPlannerTest` còn kiểm tra trên 2000 seed rằng mỗi phần luôn nằm trong khung và không bao giờ ra cách ghép toàn min hay toàn max.

##### Công thức từ đâu ra

| Thành phần                   | Nguồn gốc                                                                                                                                                                                   |
| ---------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `exp(−k·d²)`                 | Dạng **hàm Gauss** (đường cong hình chuông), nhân Gauss không chuẩn hoá `exp(−d²/(2σ²))`. Toán học chuẩn.                                                                                   |
| `k = 2`                      | **Hằng số team tự chọn** (`CLOSENESS_TO_MIDDLE`). Suy ra σ = 0,5 theo nửa độ rộng khung; điểm ở mép là `exp(−2) ≈ 0,135`. `k` càng lớn càng dồn về giữa. Chưa kiểm chứng bằng dữ liệu thật. |
| Chia cho số tổ hợp cùng tổng | **Team tự chọn**, lý do như comment trong code (xem B.3).                                                                                                                                   |
| Nhân ba trọng số             | Ba phần được xem là độc lập, xác suất đồng thời bằng tích.                                                                                                                                  |
| `target = U × W`, cộng dồn   | **Roulette wheel selection**, một dạng _inverse transform sampling_ cho phân phối rời rạc.                                                                                                  |
| Giới hạn 5 triệu tổ hợp      | Team tự chọn, chặn thời gian duyệt.                                                                                                                                                         |

##### Khi khung không khớp với template

| Khung đặt ra                                   | Kết quả                                                                                                                                             |
| ---------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------- |
| Rộng (như 23–30 phút ở trên)                   | Nhiều tổ hợp, random theo trọng số                                                                                                                  |
| Chạm đúng mức tối thiểu (ví dụ tối đa 28 phút) | Chỉ còn 1 tổ hợp: toàn số câu tối thiểu                                                                                                             |
| Thấp hơn mức tối thiểu (ví dụ 20–25 phút)      | Không tổ hợp nào lọt → quay về **cách A**, đề vẫn được tạo và có thể **vượt khung** mà không có lỗi nào hiện ra; lý do chỉ ghi trong báo cáo của đề |

#### Kết quả của bước 4

**Bước 4 chỉ trả lời một câu hỏi: mỗi dạng câu có bao nhiêu câu trong đề này.** Chưa có câu hỏi cụ thể nào được chọn ở bước này; việc chọn câu nào là Bước 6.

**Trước và sau bước 4**

|                   | Trước bước 4 (kết quả Bước 3)                                             | Sau bước 4                                                     |
| ----------------- | ------------------------------------------------------------------------- | -------------------------------------------------------------- |
| Kiểu dữ liệu      | `Requirement(taskTypeKey, standardTaskType, section, minCount, maxCount)` | `RolledRequirement(taskTypeKey, standardTaskType, section, n)` |
| Số câu            | Một **khoảng** `minCount`–`maxCount`                                      | Một **số cố định** `n`                                         |
| Ví dụ Dropdown    | 5–6 câu                                                                   | **5** câu                                                      |
| Ví dụ MC Multiple | 2–3 câu                                                                   | **2** câu                                                      |

Thứ tự các dòng giữ nguyên như Bước 3 (thứ tự này cũng là thứ tự câu trong đề). Bước 3 trả lời "đề có những dạng nào, theo thứ tự nào"; Bước 4 chốt "mỗi dạng bao nhiêu câu".

**Ví dụ Reading** (một kết quả có thể xảy ra, xác suất khoảng 65%, tức "toàn tối thiểu"):

| Dạng          | n   |
| ------------- | --- |
| Dropdown      | 5   |
| MC Multiple   | 2   |
| Re-order      | 2   |
| Drag and Drop | 4   |
| MC Single     | 2   |

Tổng 1680 giây, nằm trong khung 1380 đến 1800.

**Nơi kết quả được tạo và lưu** (`ExamBlueprintAssembler`, các dòng 103 đến 119):

1. Với mỗi dòng của Bước 3, nếu cách B lập được kế hoạch thì `n = selection.counts().getOrDefault(taskTypeKey, minCount)`; nếu không thì `n` do cách A tự chọn trong khoảng min–max bằng `roll(...)`. Kết quả là danh sách `RolledRequirement`.
2. Gộp danh sách đó thành bảng `finalCounts` (dạng câu → tổng `n`) rồi ghi vào báo cáo của đề (`selection.report(seed, finalCounts)`).
3. Nếu cách B không lập được kế hoạch, báo cáo còn ghi lý do `TIME_FRAME_INFEASIBLE`, và đề dùng cách A.

**Bước sau dùng kết quả này thế nào**

- Bước 5 (`checkStockOrThrow`, dòng 110) kiểm tra kho đủ `n` câu cho từng dạng.
- Bước 6 dùng `n` làm số câu cần bốc cho từng dạng (`Need(taskTypeKey, section, n)`, dòng 112).

Cùng seed, cùng template, cùng kho thì `n` của từng dạng luôn giống nhau.

### Bước 5. Kiểm tra ngân hàng đủ câu

Với mỗi dạng, đếm số câu đã duyệt và so với số câu vừa chọn ở bước 4. Thiếu thì ném `InsufficientQuestionBankException` kèm danh sách dạng thiếu (cần bao nhiêu, có bao nhiêu), **không ra đề**.

Bước 4 **không xét số lượng câu trong kho**, chỉ nhìn thời gian (dù nó có đọc độ dài audio để tính `stimulusSeconds`). Nên kho thiếu câu thì báo lỗi ở bước 5, không lập lại kế hoạch với số câu ít hơn. Preflight đã kiểm trước theo `maxCount` để giảm khả năng gặp lỗi này.

#### Kết quả của bước 5

Bước 5 **không tạo dữ liệu mới**. Hoặc kho đủ và danh sách `RolledRequirement` của Bước 4 được giữ nguyên để sang Bước 6, hoặc ném `InsufficientQuestionBankException` (kèm từng dạng thiếu: cần bao nhiêu, có bao nhiêu) và **không ra đề**.

### Bước 6. Bốc câu cụ thể (dùng seed)

Chỉ lấy câu đã duyệt và được phép dùng cho thi.

#### 6.1. Ưu tiên câu chưa dùng (nếu host bật)

Làm **trước khi xáo**, cho từng dạng:

```java
fresh = pool bỏ các câu trung tâm đã dùng ở các đề trước;
pool  = fresh.size() >= needed ? fresh : pool;
```

Đây là ưu tiên **mềm**: câu mới không đủ `needed` thì lấy lại **toàn bộ** pool. Báo cáo của đề ghi số câu lặp.

#### 6.2. Không có tỉ lệ CEFR

```java
Collections.shuffle(candidates,
    new Random(seed ^ taskTypeKey.hashCode() ^ section.name().hashCode()));
// lấy N câu đầu, bỏ qua câu đã có trong đề
```

Ví dụ: kho `[Q1..Q5]`, cần 2 câu. Giả sử xáo ra `[Q4, Q1, Q5, Q2, Q3]` thì lấy **Q4, Q1**. Câu đã chọn ở dạng khác thì bỏ qua, không lấy hai lần.

#### 6.3. Có tỉ lệ CEFR

Dùng `StratifiedQuestionPicker`, bốn bước nhỏ:

**(a) Chia chỉ tiêu theo kỹ năng bằng largest remainder (Hamilton), không random.**

```text
phần nguyên(mức) = floor(tổng × % / 100)
phần lẻ(mức)     = (tổng × %) mod 100
```

Số câu còn thiếu so với `tổng` giao lần lượt cho các mức có **phần lẻ lớn nhất** (hoà thì mức thấp hơn). Ví dụ (số giả định): Reading 7 câu, B1 30%, B2 50%, C1 20%.

| Mức | 7 × % / 100 | Phần nguyên | Phần lẻ | Chỉ tiêu            |
| --- | ----------- | ----------- | ------- | ------------------- |
| B1  | 2,1         | 2           | 10      | 2                   |
| B2  | 3,5         | 3           | 50      | **4** (nhận câu dư) |
| C1  | 1,4         | 1           | 40      | 1                   |

Tổng phần nguyên = 6, thiếu 1 câu → giao cho B2. Kết quả **2 / 4 / 1**, tổng đúng bằng 7. Làm tròn từng mức riêng có thể lệch tổng (10 câu, 33/33/34% làm tròn riêng cho 3+3+3 = 9; largest remainder cho 3/3/4). Chia theo **kỹ năng** chứ không theo từng dạng vì mỗi dạng chỉ có vài câu, 30% của 2 câu là vô nghĩa.

**(b) Xáo câu trong từng mức của từng dạng:**

```java
Collections.shuffle(ids, Seeds.random(seed ^ taskType.hashCode() ^ (level.ordinal() * 31L)));
```

Câu chưa gắn mức được xáo riêng và để dành dùng sau cùng.

**(c) Lấy từng câu một.** Duyệt từng dạng câu của kỹ năng, từng vị trí cần lấy. Mỗi lần chọn mức **còn nhiều chỉ tiêu nhất mà dạng câu đó còn câu ở mức ấy**; hai mức bằng nhau thì thứ tự phân xử do seed quyết định (`seed ^ skill.hashCode()`). Rồi lấy câu đầu của mức đó và trừ 1 chỉ tiêu.

Ví dụ chỉ tiêu B1 = 2, B2 = 4, C1 = 1, dạng MC single cần 4 câu rồi Re-order cần 3 câu, giả sử seed cho B1 đứng trước B2 khi hoà:

| Lần lấy      | Chỉ tiêu còn (B1, B2, C1) | Mức được chọn              | Lý do                      |
| ------------ | ------------------------- | -------------------------- | -------------------------- |
| MC 1         | (2, 4, 1)                 | B2                         | còn nhiều nhất             |
| MC 2         | (2, 3, 1)                 | B2                         | còn nhiều nhất             |
| MC 3         | (2, 2, 1)                 | B1                         | B1 = B2, seed cho B1 trước |
| MC 4         | (1, 2, 1)                 | B2                         | còn nhiều nhất             |
| Re-order 1–3 | (1, 1, 1)                 | cả ba mức, mỗi mức một câu | thứ tự theo seed           |

Cuối cùng chỉ tiêu về (0, 0, 0): 2 câu B1, 4 câu B2, 1 câu C1.

**(d) Mức cần lấy mà dạng đó hết câu.** Lấy mức **gần nhất** còn câu (tính theo khoảng cách thứ bậc, cách đều thì lấy mức **thấp hơn**). Tỉ lệ chỉ gồm B1 đến C2 thì **không lấy xuống dưới B1**. Câu chưa gắn mức dùng sau cùng. Mọi lần phải lấy mức khác với mức cần được ghi vào báo cáo (`fallbacks`).

#### Kết quả của bước 6

**Một danh sách `PickedItem` có thứ tự**: mỗi phần tử là một câu hỏi cụ thể (`questionPublicId`) đã gắn vào dạng câu của nó, đủ `n` câu cho từng dạng, theo thứ tự của Bước 3. Kèm theo, báo cáo của đề được bổ sung: báo cáo CEFR (chỉ tiêu và thực tế, các lần lấy mức thay thế `fallbacks`) nếu có tỉ lệ CEFR, và số câu lặp so với các đề trước (`repeated`).

### Bước 7. Lưu đề

- Mỗi câu nhận `orderIndex` tăng dần theo thứ tự của bước 3 (**không xáo thứ tự**).
- Đề được lưu thành snapshot đóng băng, kèm: **seed**, phiên bản thuật toán, tham chiếu template (`publicId:version`) và **báo cáo cách chọn** (số câu mỗi dạng ra sao, chỉ tiêu CEFR và thực tế, các lần lấy mức thay thế, số câu lặp).
- Sau đó session chuyển sang READY. Mọi thí sinh làm chung đề này.

#### Kết quả của bước 7 (kết quả cuối của cả quy trình)

**Một đề đã đóng băng** gắn với session, gồm danh sách câu có `orderIndex`, seed, phiên bản thuật toán, tham chiếu template (`publicId:version`) và báo cáo cách chọn. Session ở trạng thái READY. Gọi tạo đề lần nữa trên session này chỉ trả lại đề này (Bước 0).

### Ví dụ trọn vẹn: random ra một đề, từ Bước 0 đến Bước 7

Template, kho câu hỏi và khung thời gian dưới đây là **số giả định, rút gọn** để tính tay được từng bước. Seed = 1 chỉ để minh hoạ (seed thật là số 64-bit rất lớn). Mọi phép tính ghi rõ số từ đâu ra.

**Giả định chung:**

| Mục                       | Giá trị giả định                                                                                                   |
| ------------------------- | ------------------------------------------------------------------------------------------------------------------ |
| Template                  | `templatePolicy` = STANDARD_PTE (nên có Personal Introduction), đủ 4 kỹ năng, có khung thời gian                   |
| Kho câu đã duyệt          | Personal Introduction 2 câu, Read Aloud 6, Summarize Written Text 4, Dropdown 5, Re-order 3, MC Listening Single 5 |
| Tỉ lệ CEFR                | Không có (đi nhánh 6.2). Nhánh CEFR (6.3) có ví dụ riêng ở trên                                                    |
| Ưu tiên câu chưa dùng     | Tắt                                                                                                                |
| Trần tổng thời gian cả đề | 1000 giây                                                                                                          |

Các dòng của template (đây là dữ liệu của Bước 2):

| Dạng câu                    | Kỹ năng   | Số câu min–max | Giây/câu |
| --------------------------- | --------- | -------------- | -------- |
| READ_ALOUD                  | Speaking  | 2–3            | 100      |
| SUMMARIZE_WRITTEN_TEXT      | Writing   | 1–1            | 150      |
| FILL_IN_THE_BLANKS_DROPDOWN | Reading   | 2–3            | 100      |
| RE_ORDER_PARAGRAPHS         | Reading   | 1–1            | 100      |
| MC_LISTENING_SINGLE         | Listening | 1–1            | 100      |

Khung thời gian: Speaking & Writing **350–470** giây, Reading **290–410** giây, Listening **80–120** giây.

#### Bước 0. Cổng kiểm tra

Giả sử host bấm "Tạo đề" với `idempotencyKey` không rỗng, session đang DRAFT, preflight không có issue, rubric đang active. Cả sáu cổng đạt nên đi tiếp. Chưa có dữ liệu đề nào.

#### Bước 1. Bốc seed

`secureRandom.nextLong()` cho một số `long`. Giả sử ra **seed = 1**. Seed này được truyền xuống mọi bước sau.

Khi một bước cần số ngẫu nhiên, nó gọi `Seeds.random(seed)`. Với seed = 1 (chạy thật công thức):

| Dòng code                      | Giá trị `z`          |
| ------------------------------ | -------------------- |
| `z = seed + GOLDEN_GAMMA`      | -7046029254386353130 |
| `z = (z ^ (z >>> 30)) * MIX_1` | -5948977606990341989 |
| `z = (z ^ (z >>> 27)) * MIX_2` | -7995527689642047718 |
| `start = z ^ (z >>> 31)`       | -7995527694508729151 |

`new Random(start)` rồi `nextDouble()` lần đầu cho **u = 0,924502**. Số này sẽ dùng ở Bước 4.

#### Bước 2. Đọc template

Lấy template ACTIVE ở bảng trên. Session không chọn kỹ năng nên `selectedSections` là cả 4 kỹ năng. Session không có CEFR, template cũng không, nên không có tỉ lệ CEFR.

#### Bước 3. Dựng danh sách yêu cầu

Duyệt kỹ năng theo thứ tự Speaking, Writing, Reading, Listening. Vì template không phải CUSTOM nên **Personal Introduction (1–1) đứng đầu Speaking**:

| Vị trí | Dạng câu                    | min–max |
| ------ | --------------------------- | ------- |
| 1      | PERSONAL_INTRODUCTION       | 1–1     |
| 2      | READ_ALOUD                  | 2–3     |
| 3      | SUMMARIZE_WRITTEN_TEXT      | 1–1     |
| 4      | FILL_IN_THE_BLANKS_DROPDOWN | 2–3     |
| 5      | RE_ORDER_PARAGRAPHS         | 1–1     |
| 6      | MC_LISTENING_SINGLE         | 1–1     |

#### Bước 4. Chọn số câu (cách B, vì có khung thời gian và đủ 4 kỹ năng)

Personal Introduction không nằm trong kế hoạch B nên lấy `minCount` = 1. Năm dòng còn lại do planner chọn.

**4.1. Liệt kê tổ hợp từng phần** (tổng giây = số câu × giây/câu, cộng các dạng trong phần):

- **Speaking & Writing:** READ_ALOUD 2 hoặc 3, SUMMARIZE_WRITTEN_TEXT 1.
  - READ_ALOUD 2: 2 × 100 + 1 × 150 = **350** (trong 350–470).
  - READ_ALOUD 3: 3 × 100 + 1 × 150 = **450** (trong 350–470).
- **Reading:** Dropdown 2 hoặc 3, Re-order 1.
  - Dropdown 2: 2 × 100 + 1 × 100 = **300** (trong 290–410).
  - Dropdown 3: 3 × 100 + 1 × 100 = **400** (trong 290–410).
- **Listening:** MC Listening Single 1: 1 × 100 = **100** (trong 80–120).

**4.2. Chấm trọng số từng tổ hợp** (`exp(−2d²) / số tổ hợp cùng tổng`; ở đây mỗi tổng chỉ có 1 tổ hợp nên mẫu số bằng 1):

- Speaking & Writing: giữa khung (350 + 470) / 2 = 410, nửa rộng (470 − 350) / 2 = 60.
  - Tổng 350: d = (350 − 410) / 60 = −1; 2d² = 2; `exp(−2)` ≈ **0,1353**.
  - Tổng 450: d = (450 − 410) / 60 = 0,6667; d² = 0,4444; 2d² = 0,8889; `exp(−0,8889)` ≈ **0,4111**.
- Reading: giữa khung (290 + 410) / 2 = 350, nửa rộng (410 − 290) / 2 = 60.
  - Tổng 300: d = (300 − 350) / 60 = −0,8333; d² = 0,6944; 2d² = 1,3889; `exp(−1,3889)` ≈ **0,2494**.
  - Tổng 400: d = (400 − 350) / 60 = +0,8333; cùng kết quả **0,2494**.
- Listening: giữa khung (80 + 120) / 2 = 100, nửa rộng (120 − 80) / 2 = 20. Tổng 100: d = 0; `exp(0)` = **1**.

**4.3. Ghép ba phần.** Số cách ghép = 2 × 2 × 1 = 4. Trọng số cả đề = tích ba trọng số. Liệt kê theo thứ tự "bánh xe đồng hồ" (phần cuối đổi nhanh nhất):

| #   | Speaking & Writing | Reading | Listening | Tổng giây | Tích trọng số                     | Ghi chú                                                                 |
| --- | ------------------ | ------- | --------- | --------- | --------------------------------- | ----------------------------------------------------------------------- |
| 1   | 350                | 300     | 100       | 750       | 0,1353 × 0,2494 × 1               | **Toàn min** (mọi dạng ở số câu tối thiểu) nên trọng số bị đặt về **0** |
| 2   | 350                | 400     | 100       | 850       | 0,1353 × 0,2494 × 1 = **0,03375** |                                                                         |
| 3   | 450                | 300     | 100       | 850       | 0,4111 × 0,2494 × 1 = **0,10251** |                                                                         |
| 4   | 450                | 400     | 100       | 950       | 0,4111 × 0,2494 × 1               | **Toàn max** nên trọng số bị đặt về **0**                               |

Cả 4 cách đều có tổng ≤ trần 1000 giây nên đều hợp lệ. Tổng trọng số `W` = 0 + 0,03375 + 0,10251 + 0 = **0,13626**.

**4.4. Roulette.** `u` = 0,924502 (Bước 1). `target = u × W = 0,924502 × 0,13626 ≈ 0,12597`. Cộng dồn từng cách ghép và dừng ở cộng dồn đầu tiên ≥ target:

| #   | Trọng số | Cộng dồn | Cộng dồn ≥ 0,12597? |
| --- | -------- | -------- | ------------------- |
| 1   | 0        | 0        | Bỏ qua (trọng số 0) |
| 2   | 0,03375  | 0,03375  | Không               |
| 3   | 0,10251  | 0,13626  | **Có** → chọn       |

Chọn **cách ghép #3**: Speaking & Writing = 450, Reading = 300, Listening = 100, tổng 850 giây.

**4.5. Đổi cách ghép #3 thành số câu:**

| Dạng câu                    | Số câu `n` | Kiểm tra giây                   |
| --------------------------- | ---------- | ------------------------------- |
| PERSONAL_INTRODUCTION       | 1          | (không tính giờ)                |
| READ_ALOUD                  | **3**      | 3 × 100 = 300                   |
| SUMMARIZE_WRITTEN_TEXT      | **1**      | 1 × 150 = 150, cộng 300 = 450 ✔ |
| FILL_IN_THE_BLANKS_DROPDOWN | **2**      | 2 × 100 = 200                   |
| RE_ORDER_PARAGRAPHS         | **1**      | 1 × 100 = 100, cộng 200 = 300 ✔ |
| MC_LISTENING_SINGLE         | **1**      | 1 × 100 = 100 ✔                 |

Tổng 9 câu. Đây là **kết quả của Bước 4**.

#### Bước 5. Kiểm tra kho

So số câu cần với số câu trong kho:

| Dạng câu                    | Cần | Có trong kho | Đủ? |
| --------------------------- | --- | ------------ | --- |
| PERSONAL_INTRODUCTION       | 1   | 2            | ✔   |
| READ_ALOUD                  | 3   | 6            | ✔   |
| SUMMARIZE_WRITTEN_TEXT      | 1   | 4            | ✔   |
| FILL_IN_THE_BLANKS_DROPDOWN | 2   | 5            | ✔   |
| RE_ORDER_PARAGRAPHS         | 1   | 3            | ✔   |
| MC_LISTENING_SINGLE         | 1   | 5            | ✔   |

Mọi dạng đủ nên đi tiếp. (Nếu READ_ALOUD chỉ có 2 câu thì ném `InsufficientQuestionBankException`: cần 3, có 2.)

#### Bước 6. Bốc câu cụ thể (nhánh 6.2, không có CEFR)

Với mỗi dạng, xáo kho bằng `new Random(seed ^ taskTypeKey.hashCode() ^ section.name().hashCode())` rồi lấy `n` câu đầu. Gọi các câu trong kho của mỗi dạng là Q1, Q2, ... (giả sử kho trả về theo thứ tự này). Kết quả xáo **chạy thật** với seed = 1:

| Dạng câu                    | Kho   | Thứ tự sau xáo         | Lấy `n` đầu    |
| --------------------------- | ----- | ---------------------- | -------------- |
| PERSONAL_INTRODUCTION       | Q1–Q2 | Q1, Q2                 | **Q1**         |
| READ_ALOUD                  | Q1–Q6 | Q4, Q1, Q6, Q5, Q2, Q3 | **Q4, Q1, Q6** |
| SUMMARIZE_WRITTEN_TEXT      | Q1–Q4 | Q1, Q3, Q2, Q4         | **Q1**         |
| FILL_IN_THE_BLANKS_DROPDOWN | Q1–Q5 | Q3, Q4, Q2, Q5, Q1     | **Q3, Q4**     |
| RE_ORDER_PARAGRAPHS         | Q1–Q3 | Q1, Q2, Q3             | **Q1**         |
| MC_LISTENING_SINGLE         | Q1–Q5 | Q2, Q5, Q4, Q3, Q1     | **Q2**         |

Mỗi dạng có seed xáo riêng (do `hashCode` của tên dạng và tên kỹ năng khác nhau) nên các lần xáo không bị giống nhau.

#### Bước 7. Lưu đề

Mỗi câu nhận `orderIndex` tăng dần theo thứ tự Bước 3 (không xáo thứ tự):

| orderIndex | Kỹ năng   | Dạng câu                    | Câu |
| ---------- | --------- | --------------------------- | --- |
| 0          | Speaking  | PERSONAL_INTRODUCTION       | Q1  |
| 1          | Speaking  | READ_ALOUD                  | Q4  |
| 2          | Speaking  | READ_ALOUD                  | Q1  |
| 3          | Speaking  | READ_ALOUD                  | Q6  |
| 4          | Writing   | SUMMARIZE_WRITTEN_TEXT      | Q1  |
| 5          | Reading   | FILL_IN_THE_BLANKS_DROPDOWN | Q3  |
| 6          | Reading   | FILL_IN_THE_BLANKS_DROPDOWN | Q4  |
| 7          | Reading   | RE_ORDER_PARAGRAPHS         | Q1  |
| 8          | Listening | MC_LISTENING_SINGLE         | Q2  |

(Các "Q1, Q4..." thuộc kho của từng dạng riêng, không phải cùng một danh sách.) Đề được lưu thành snapshot đóng băng kèm seed = 1, phiên bản thuật toán, `publicId:version` của template và báo cáo cách chọn. Session chuyển sang READY. Gọi lại với cùng seed, template và kho sẽ ra đúng đề này.

**Kiểm chứng và giả định:**

- Các phép tính ở Bước 4 và các lần xáo ở Bước 6 đã **chạy thật** bằng bản sao công thức trong một file Java riêng: trọng số, `W` = 0,136258, `target` = 0,125971 và thứ tự xáo khớp bảng trên. Không chạy qua chính code dự án.
- Template, kho, khung thời gian, trần 1000 giây và seed = 1 là **số giả định**.
- Thứ tự ghép ba phần (Speaking & Writing, Reading, Listening) và thứ tự kho câu Q1, Q2... là giả định. Nếu thứ tự ghép khác, cách ghép #2 và #3 có thể đổi chỗ và kết quả với cùng `u` có thể khác.
- "Toàn min" và "toàn max" được hiểu là mọi dạng câu trong cả đề cùng ở số câu tối thiểu hoặc tối đa, theo `isAllMinimum`/`isAllMaximum` của `PartCombos`.
- Trong hệ thống thật thường có tỉ lệ CEFR, nên Bước 6 đi nhánh 6.3 thay vì 6.2.

---

## 4. Seed và việc trộn seed

**Vấn đề.** `new Random(1)` và `new Random(2)` cho những giá trị đầu **gần giống nhau**, nên seed nhỏ liền nhau cho đề gần giống nhau.

**Cách xử lý (`Seeds.random`).** Trộn seed bằng bước hoàn tất (finalizer) của **SplitMix64**, rồi đưa kết quả vào `new Random(...)`:

```java
long z = seed + 0x9E3779B97F4A7C15L;
z = (z ^ (z >>> 30)) * 0xBF58476D1CE4E5B9L;
z = (z ^ (z >>> 27)) * 0x94D049BB133111EBL;
return new Random(z ^ (z >>> 31));
```

Chú ý: code **không** dùng SplitMix64 làm bộ sinh số chính. Nó chỉ dùng phần trộn **một lần** để biến seed thành seed khác. Phần sinh nhiều số về sau là `java.util.Random`, giữ trạng thái bên trong nó.

| Thành phần                                | Nguồn gốc                                                                                                                                              |
| ----------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| SplitMix64                                | Steele, Lea, Flood (2014), _Fast Splittable Pseudorandom Number Generators_, OOPSLA; cũng là cơ sở của `java.util.SplittableRandom`.                   |
| Hằng `0x9E3779B97F4A7C15`                 | Xấp xỉ 2⁶⁴ chia cho tỉ lệ vàng, làm tròn thành số lẻ.                                                                                                  |
| Hai hằng nhân và các bước dịch 30, 27, 31 | Hàm trộn bit biến thể của MurmurHash3 finalizer (David Stafford). Mục đích: **hiệu ứng thác**, đổi 1 bit đầu vào làm khoảng một nửa số bit đầu ra đổi. |

**Điểm không đồng nhất trong code:** cách A (bước 4) và nhánh không CEFR (bước 6.2) dùng `new Random(seed ^ hash)` **trực tiếp**, không qua trộn; còn planner cách B và `StratifiedQuestionPicker` dùng `Seeds.random`. Seed của các dạng câu trong cách A chỉ khác nhau ở 32 bit thấp (do `hashCode` 32 bit), tức là các seed "gần nhau" theo đúng nghĩa comment của `Seeds.java` cảnh báo. Tôi chưa đo tương quan thực tế; thực tế seed gốc là số ngẫu nhiên 64-bit nên khó thấy vấn đề, nhưng đây là điểm có thể cải thiện bằng cách gọi `Seeds.random(seed ^ hash)`.

---

## 5. Khi nào cùng seed vẫn ra đề khác

Cùng seed chỉ cho cùng đề khi các đầu vào khác không đổi. Đề đổi khi:

- **Ngân hàng câu** thay đổi (thêm, xoá, đổi trạng thái duyệt).
- **Template** hoặc **tỉ lệ CEFR** thay đổi.
- **Code chọn câu** thay đổi.
- **Lịch sử câu đã dùng** thay đổi (khi bật ưu tiên câu chưa dùng).

Vì vậy đề đã tạo được **lưu thành snapshot đóng băng**. Seed dùng để giải thích và kiểm tra lại; việc cho thí sinh làm bài luôn dùng snapshot, không sinh lại từ seed. Nói với hội đồng: "tái hiện được với cùng dữ liệu", đừng nói "luôn ra y hệt".

---

## 6. Giới hạn đã biết

1. Cách B **không xét số lượng câu trong kho**. Kho thiếu câu thì báo lỗi ở bước 5, không lập lại kế hoạch.
2. Cách B bị bỏ qua (quay về cách A, không báo lỗi) khi không có tổ hợp lọt khung hoặc quá 5 triệu tổ hợp. Đề sinh ra khi đó có thể **không nằm trong khung thời gian**. Tôi chưa thấy chỗ nào chặn khung vô lý (thấp hơn mức tối thiểu) ngay lúc lưu template; chưa đọc hết `ExamTimeFrameRules`.
3. Ưu tiên câu chưa dùng là mềm: không đủ câu mới thì vẫn lặp.
4. Tổng thời gian tối đa của đề là trần mềm: không cách ghép nào thoả thì bỏ qua.
5. Các hằng số (`k = 2`, 5 triệu tổ hợp, ưu tiên mức thấp khi hoà) do team chọn, **chưa kiểm chứng bằng dữ liệu thật**.
6. `stimulusSeconds` là một số trung vị cho cả dạng câu, không phản ánh độ dài từng câu cụ thể.
7. Code còn hàm `assembleRandomBlueprint` dùng `new Random()` **không seed** (luồng cũ). Chưa xác nhận còn được gọi ở đâu không.
8. Số câu và giây mỗi câu lấy từ bảng "APEUni V5" (nguồn bên thứ ba, theo comment trong test của code), chưa đối chiếu được với Pearson. Khung thời gian khớp trang format mới của Pearson ở Speaking & Writing và Listening, lệch 1 phút ở Reading (23 so với 22 phút), và tổng 135 phút không khớp "khoảng 2 giờ".
9. Thời gian làm bài thật (`reading_seconds` = 2220, `listening_seconds` = 2790) lớn hơn mép trên của khung, nên khung dùng để chọn số câu và thời gian làm bài không trùng nhau. Chưa tìm hiểu hệ quả.

---

## 7. Hỏi nhanh đáp nhanh

| Câu hỏi                                           | Trả lời                                                                                                                                             |
| ------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------- |
| Random ra đề là random cái gì?                    | Hai thứ: mỗi dạng lấy bao nhiêu câu, và cụ thể những câu nào. Thứ tự câu theo template, không random.                                               |
| Mỗi học viên một đề khác nhau à?                  | Không. Một session có một đề đóng băng, mọi thí sinh làm chung.                                                                                     |
| Seed có phải mã đề không?                         | Không. Seed là số đầu vào để dựng nội dung đề; mã đề là nhãn gọi đề.                                                                                |
| Tại sao lưu seed?                                 | Để tái hiện và giải thích đề đã ra (với cùng ngân hàng câu và template).                                                                            |
| Số câu 5–6 mỗi dạng ai đặt?                       | Template. Template chuẩn do migration nạp; host chỉnh được trong khoảng của bản gốc. Thuật toán chọn số cụ thể trong khoảng.                        |
| Tại sao có cách B mà không random thuần?          | Random thuần có thể cho phần thi dài hơn khung (ví dụ Reading tối đa 37 phút so với khung 30 phút). Cách B ép vào khung và ưu tiên độ dài vừa phải. |
| Tại sao hàm Gauss cho trọng số?                   | Để đề có độ dài vừa phải phổ biến nhất, đề sát mép vẫn có thể ra nhưng hiếm. `k = 2` là hằng số team chọn.                                          |
| Cách B không dùng random sao?                     | Phần liệt kê và chấm điểm không random. Random chỉ xuất hiện ở bước bốc cuối (roulette) và ở bước bốc câu.                                          |
| Tại sao largest remainder?                        | Làm tròn từng mức có thể lệch tổng; largest remainder luôn cho tổng đúng bằng số câu cần.                                                           |
| Khung thời gian không hợp lý thì sao?             | Cách B bỏ cuộc, quay về cách A, đề vẫn tạo và có thể vượt khung, không có lỗi hiển thị.                                                             |
| Kho thiếu câu thì sao?                            | Báo lỗi kèm danh sách dạng thiếu, không ra đề. Preflight kiểm trước theo `maxCount`.                                                                |
| Ưu tiên câu chưa dùng có đảm bảo không lặp không? | Không. Không đủ câu mới thì dùng lại toàn bộ pool.                                                                                                  |
| Tại sao SplitMix64?                               | Để seed nhỏ liền nhau (1, 2, 3) không cho đề gần giống nhau. Seed thật là số 64-bit ngẫu nhiên nên ít gặp vấn đề này.                               |
| `idempotencyKey` do ai tạo?                       | Frontend (`crypto.randomUUID()`). Backend chỉ yêu cầu không rỗng và không lưu; chống tạo đề hai lần nhờ khoá dòng session và trạng thái READY.      |

---

## 8. Điều đã kiểm chứng và chưa kiểm chứng

- **Đã đọc code để xác nhận:** các bước 0 đến 7 ở trên, công thức `d`/`weight`, roulette, hai bộ lọc ghép ba phần, largest remainder, xáo và chọn mức CEFR, `FreshQuestions`, `Seeds.random`, vị trí sinh `idempotencyKey` ở frontend, và việc `SecureRandom` cũng dùng cho license key, mật khẩu.
- **Đã kiểm chứng thêm bằng dữ liệu và code chạy thật:** template ACTIVE trong DB (khung, section và số câu của năm dạng Reading); `PartCombos` và `BalancedCountPlanner` trên dữ liệu Reading thật (6 tổ hợp, xác suất trùng phép tính tay); phân phối trên 20.000 seed; đối chiếu khung thời gian với trang format của Pearson.
- **Chưa kiểm chứng:** truy vấn lấy câu "đã duyệt" và thứ tự cố định của danh sách từ DB; nhánh ưu tiên câu chưa dùng bên trong `StratifiedDraw`; tương quan thực tế của cách A; số câu và giây mỗi câu so với Pearson; các ví dụ CEFR (Reading 7 câu, B1/B2/C1) là số giả định tính tay, chưa chạy `StratifiedQuestionPicker`; phép tính ví dụ nhỏ (khung 900–1000 giây) cũng tính tay.
