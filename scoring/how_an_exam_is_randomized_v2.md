# Random một đề thi: chạy thật với template chuẩn PTE

> Tài liệu này chỉ nói **làm gì ở mỗi bước, tính ra con số nào và vì sao ra con số đó**. Lý do thiết kế nằm ở `how_an_exam_is_randomized.md`.
>
> **Đây là một lần chạy thật**, không phải số tự đặt:
>
> - Template: template chuẩn PTE đang ACTIVE trong DB (`PTE_Score_Template`, 22 dạng câu, `publicId` 96e16a88-98c5-42e5-bcaf-0ed5c0201fd1, version 5).
> - Kho câu hỏi: dữ liệu thật trong DB (86 câu đạt điều kiện thi).
> - Thuật toán: chạy đúng các lớp thật của `pte-api` (`BalancedCountPlanner`, `PartCombos`, `JointSearch`, `Seeds`, `StratifiedQuestionPicker`).
> - Seed: một số 64-bit ngẫu nhiên thật, bốc bằng `SecureRandom`.
>
> Mọi con số bên dưới đều có cách tính ghi kèm để bạn tự kiểm tra bằng máy tính. Số thập phân dùng dấu phẩy. Mã câu hỏi được rút gọn còn 8 ký tự đầu của UUID.

## Bức tranh tổng

```
Bước 0  Kiểm tra điều kiện
Bước 1  Bốc seed
Bước 2  Đọc template
Bước 3  Dựng danh sách yêu cầu (dạng nào, từ bao nhiêu đến bao nhiêu câu)
Bước 4  Chốt số câu cụ thể cho từng dạng        <- dùng seed
Bước 5  Kiểm tra kho đủ câu
Bước 6  Bốc câu hỏi cụ thể                       <- dùng seed
Bước 7  Lưu đề
```

---

## Bước 0: Kiểm tra điều kiện tạo đề

Các cổng chạy theo thứ tự, cổng nào không đạt thì dừng ngay.

| #   | Cổng                                                          | Không đạt thì                                                |
| --- | ------------------------------------------------------------- | ------------------------------------------------------------ |
| 1   | `idempotencyKey` có giá trị, không rỗng                       | Từ chối                                                      |
| 2   | Khóa dòng session trong DB, rồi kiểm tra tenant còn hoạt động | Request đến sau chờ khóa; tenant không hoạt động thì báo lỗi |
| 3   | Session đã READY?                                             | Trả lại đề cũ, dừng, không bốc seed mới                      |
| 4   | Session đang DRAFT?                                           | Báo lỗi                                                      |
| 5   | Preflight đạt (`ready = true`)                                | Báo lỗi kèm lý do                                            |
| 6   | Có phiên bản rubric active                                    | Báo lỗi                                                      |

Preflight kiểm tra: kho đủ câu cho template, gói đăng ký dùng được, khung giờ nằm trong gói, không trùng giờ với session khác, không vượt sức chứa, có ít nhất 1 thí sinh đủ điều kiện.

**Ví dụ:** session đang DRAFT, chưa có đề, các cổng 1 đến 6 đều đạt.

**Kết quả Bước 0:** đi tiếp sang Bước 1.

---

## Bước 1: Bốc seed

```
seed = secureRandom.nextLong()
```

Bốc đúng một lần cho lần tạo đề này, rồi truyền xuống Bước 4 và Bước 6. Cùng seed (cùng kho câu, template, lịch sử câu đã dùng) thì ra đúng cùng đề.

**Ví dụ (bốc thật):**

```
seed = 4629081845126240249
```

**Kết quả Bước 1:** `seed = 4629081845126240249`.

---

## Bước 2: Đọc template

- Lấy template ACTIVE của session. Không ACTIVE thì lỗi `TemplateNotActiveException`.
- Kỹ năng thi = tất cả kỹ năng của template. Session thi đủ 4 kỹ năng.
- Tỉ lệ CEFR: session có thì dùng của session, không thì dùng của template, cả hai rỗng thì không có tỉ lệ.

**Ví dụ:** template chuẩn PTE có 22 dạng câu, khung thời gian và tỉ lệ CEFR như sau.

| Phần                                | Khung thời gian (giây) | Quy ra phút |
| ----------------------------------- | ---------------------- | ----------- |
| Speaking & Writing                  | 4560 đến 5040          | 76 đến 84   |
| Reading                             | 1380 đến 1800          | 23 đến 30   |
| Listening                           | 1860 đến 2340          | 31 đến 39   |
| Trần tổng cả đề (`totalMaxSeconds`) | 8100                   | 135         |

| Mức CEFR  | A1  | A2  | B1  | B2  | C1  | C2  |
| --------- | --- | --- | --- | --- | --- | --- |
| Tỉ lệ (%) | 1   | 1   | 24  | 22  | 29  | 23  |

**Kết quả Bước 2:** template (22 dòng min-max, khung thời gian), tập kỹ năng = 4, tỉ lệ CEFR như bảng trên.

---

## Bước 3: Dựng danh sách yêu cầu

Hàm `buildRequirements` xếp template thành danh sách phẳng, mỗi dòng là `Requirement(taskTypeKey, section, minCount, maxCount)`.

Thứ tự xếp:

1. Theo section: SPEAKING, WRITING, READING, LISTENING.
2. Trong section: theo `sequence` của template. Riêng SUMMARIZE_SPOKEN_TEXT của Listening luôn đứng đầu section.
3. Template không phải CUSTOM thì thêm PERSONAL_INTRODUCTION (1 đến 1) vào đầu Speaking.

**Ví dụ:** template chuẩn cho 22 dòng, thêm PERSONAL_INTRODUCTION là 23 yêu cầu.

| STT | Section   | Dạng                                            | min - max |
| --- | --------- | ----------------------------------------------- | --------- |
| 1   | SPEAKING  | PERSONAL_INTRODUCTION (tự thêm)                 | 1 - 1     |
| 2   | SPEAKING  | READ_ALOUD                                      | 6 - 7     |
| 3   | SPEAKING  | REPEAT_SENTENCE                                 | 10 - 12   |
| 4   | SPEAKING  | DESCRIBE_IMAGE                                  | 5 - 6     |
| 5   | SPEAKING  | RE_TELL_LECTURE                                 | 2 - 3     |
| 6   | SPEAKING  | ANSWER_SHORT_QUESTION                           | 5 - 6     |
| 7   | SPEAKING  | SUMMARIZE_GROUP_DISCUSSION                      | 2 - 3     |
| 8   | SPEAKING  | RESPOND_TO_A_SITUATION                          | 2 - 3     |
| 9   | WRITING   | SUMMARIZE_WRITTEN_TEXT                          | 2 - 2     |
| 10  | WRITING   | WRITE_ESSAY                                     | 1 - 1     |
| 11  | READING   | FILL_IN_THE_BLANKS_DROPDOWN                     | 5 - 6     |
| 12  | READING   | MC_READING_MULTIPLE                             | 2 - 3     |
| 13  | READING   | RE_ORDER_PARAGRAPHS                             | 2 - 3     |
| 14  | READING   | FILL_IN_THE_BLANKS_DRAG_AND_DROP                | 4 - 5     |
| 15  | READING   | MC_READING_SINGLE                               | 2 - 3     |
| 16  | LISTENING | SUMMARIZE_SPOKEN_TEXT (luôn đứng đầu Listening) | 1 - 1     |
| 17  | LISTENING | MC_LISTENING_MULTIPLE                           | 2 - 3     |
| 18  | LISTENING | FILL_IN_THE_BLANKS_TYPE_IN                      | 2 - 3     |
| 19  | LISTENING | HIGHLIGHT_CORRECT_SUMMARY                       | 2 - 3     |
| 20  | LISTENING | MC_LISTENING_SINGLE                             | 2 - 3     |
| 21  | LISTENING | SELECT_MISSING_WORD                             | 1 - 2     |
| 22  | LISTENING | HIGHLIGHT_INCORRECT_WORDS                       | 2 - 3     |
| 23  | LISTENING | WRITE_FROM_DICTATION                            | 3 - 4     |

**Kết quả Bước 3:** 23 yêu cầu có thứ tự; mỗi dòng vẫn là một khoảng, chưa có số cụ thể.

---

## Bước 4: Chốt số câu cho từng dạng (dùng seed)

Chọn cách làm:

| Điều kiện                                           | Cách                                   |
| --------------------------------------------------- | -------------------------------------- |
| Template có khung thời gian **và** thi đủ 4 kỹ năng | **Cách B**: cân theo khung thời gian   |
| Còn lại                                             | Cách A: random đơn giản theo từng dạng |
| Cách B không lập được kế hoạch                      | Quay về Cách A, không báo lỗi          |

Template chuẩn có khung thời gian và session thi đủ 4 kỹ năng, nên chạy **Cách B**. (Cách A được trình bày cuối bước, như một nhánh rẽ.)

Lưu ý: PERSONAL_INTRODUCTION là dòng tự thêm nên **không** tham gia tính thời gian của Cách B; nó luôn là 1 câu. Cách B chỉ làm việc với 22 dòng của template.

### B.1. Tính số giây cho một câu của mỗi dạng

```
giây/câu = prepSeconds + responseSeconds + stimulusSeconds
```

- `prepSeconds`, `responseSeconds`: số trong template.
- `stimulusSeconds`: thời gian phát audio đề **trước khi** đồng hồ trả lời chạy. Chỉ 5 dạng có cờ `isStimulusBeforeTimer` (REPEAT_SENTENCE, RE_TELL_LECTURE, ANSWER_SHORT_QUESTION, SUMMARIZE_GROUP_DISCUSSION, RESPOND_TO_A_SITUATION); các dạng khác bằng 0.
- Với 5 dạng đó, `stimulusSeconds` = **trung vị** độ dài audio của các câu đang trong kho. Số câu chẵn thì lấy trung bình hai số giữa rồi làm tròn; số câu lẻ thì lấy số giữa.

**Tính trung vị thật từ kho:**

| Dạng                       | Độ dài audio đã sắp xếp (giây)             | Số câu    | Số giữa               | Trung vị                                |
| -------------------------- | ------------------------------------------ | --------- | --------------------- | --------------------------------------- |
| REPEAT_SENTENCE            | 3, 4, 5, 6, 6, **6**, **6**, 6, 7, 7, 7, 7 | 12 (chẵn) | vị trí 6 và 7: 6 và 6 | (6 + 6) / 2 = **6**                     |
| RE_TELL_LECTURE            | 68, **85**, 100                            | 3 (lẻ)    | vị trí 2              | **85**                                  |
| ANSWER_SHORT_QUESTION      | 3, 4, **4**, **5**, 5, 5                   | 6 (chẵn)  | vị trí 3 và 4: 4 và 5 | (4 + 5) / 2 = 4,5, làm tròn thành **5** |
| SUMMARIZE_GROUP_DISCUSSION | 82, **86**, 91                             | 3 (lẻ)    | vị trí 2              | **86**                                  |
| RESPOND_TO_A_SITUATION     | 15, **18**, 18                             | 3 (lẻ)    | vị trí 2              | **18**                                  |

**Giây/câu của cả 22 dạng:**

| Dạng                             | prep | response | stimulus | Giây/câu |
| -------------------------------- | ---- | -------- | -------- | -------- |
| READ_ALOUD                       | 35   | 35       | 0        | 70       |
| REPEAT_SENTENCE                  | 0    | 15       | 6        | 21       |
| DESCRIBE_IMAGE                   | 25   | 40       | 0        | 65       |
| RE_TELL_LECTURE                  | 10   | 40       | 85       | 135      |
| ANSWER_SHORT_QUESTION            | 0    | 10       | 5        | 15       |
| SUMMARIZE_GROUP_DISCUSSION       | 10   | 120      | 86       | 216      |
| RESPOND_TO_A_SITUATION           | 10   | 40       | 18       | 68       |
| SUMMARIZE_WRITTEN_TEXT           | 0    | 600      | 0        | 600      |
| WRITE_ESSAY                      | 0    | 1200     | 0        | 1200     |
| FILL_IN_THE_BLANKS_DROPDOWN      | 0    | 120      | 0        | 120      |
| MC_READING_MULTIPLE              | 0    | 90       | 0        | 90       |
| RE_ORDER_PARAGRAPHS              | 0    | 120      | 0        | 120      |
| FILL_IN_THE_BLANKS_DRAG_AND_DROP | 0    | 120      | 0        | 120      |
| MC_READING_SINGLE                | 0    | 90       | 0        | 90       |
| SUMMARIZE_SPOKEN_TEXT            | 0    | 600      | 0        | 600      |
| MC_LISTENING_MULTIPLE            | 0    | 90       | 0        | 90       |
| FILL_IN_THE_BLANKS_TYPE_IN       | 0    | 120      | 0        | 120      |
| HIGHLIGHT_CORRECT_SUMMARY        | 0    | 90       | 0        | 90       |
| MC_LISTENING_SINGLE              | 0    | 90       | 0        | 90       |
| SELECT_MISSING_WORD              | 0    | 90       | 0        | 90       |
| HIGHLIGHT_INCORRECT_WORDS        | 0    | 120      | 0        | 120      |
| WRITE_FROM_DICTATION             | 0    | 120      | 0        | 120      |

**Kết quả B.1:** mỗi dạng có một số giây/câu, dùng cho B.2 và B.3.

### B.2. Liệt kê các tổ hợp số câu lọt khung của từng phần

Cách B chia 22 dạng thành ba phần: **Speaking & Writing** (9 dạng), **Reading** (5 dạng), **Listening** (8 dạng). Với mỗi phần:

1. Duyệt mọi bộ số câu (mỗi dạng một số trong khoảng min - max của nó).
2. Tổng thời gian của bộ = cộng (số câu × giây/câu) của mọi dạng trong phần.
3. Giữ bộ có tổng nằm trong khung của phần (kể cả đúng mép).

Bước này không random.

#### Phần Reading (khung 1380 đến 1800)

Tổng nhỏ nhất (mọi dạng lấy min):

```
5 × 120 + 2 × 90 + 2 × 120 + 4 × 120 + 2 × 90
= 600 + 180 + 240 + 480 + 180 = 1680
```

Từ 1680, thêm 1 câu vào một dạng làm tổng tăng đúng bằng giây/câu của dạng đó:

| Thêm 1 câu vào                          | Tổng mới | Trong khung (≤ 1800)? |
| --------------------------------------- | -------- | --------------------- |
| FILL_IN_THE_BLANKS_DROPDOWN (+120)      | 1800     | Có (đúng mép trên)    |
| MC_READING_MULTIPLE (+90)               | 1770     | Có                    |
| RE_ORDER_PARAGRAPHS (+120)              | 1800     | Có (đúng mép trên)    |
| FILL_IN_THE_BLANKS_DRAG_AND_DROP (+120) | 1800     | Có (đúng mép trên)    |
| MC_READING_SINGLE (+90)                 | 1770     | Có                    |

Thêm 2 câu thì ít nhất tăng 90 + 90 = 180, tổng ≥ 1860 > 1800, bị loại. Vậy Reading có đúng **1 + 5 = 6 tổ hợp**:

| Tổ hợp        | Dropdown | MC Multiple | Re-order | Drag&Drop | MC Single | Tổng (giây) |
| ------------- | -------- | ----------- | -------- | --------- | --------- | ----------- |
| R0 (toàn min) | 5        | 2           | 2        | 4         | 2         | 1680        |
| R1            | 5        | 2           | 2        | 4         | 3         | 1770        |
| R2            | 5        | 2           | 2        | 5         | 2         | 1800        |
| R3            | 5        | 2           | 3        | 4         | 2         | 1800        |
| R4            | 5        | 3           | 2        | 4         | 2         | 1770        |
| R5            | 6        | 2           | 2        | 4         | 2         | 1800        |

(Thứ tự R0 đến R5 là thứ tự code duyệt: dạng đầu danh sách ở vòng ngoài, dạng cuối đổi nhanh nhất.)

#### Phần Listening (khung 1860 đến 2340)

Tổng nhỏ nhất:

```
600 + 2×90 + 2×120 + 2×90 + 2×90 + 1×90 + 2×120 + 3×120
= 600 + 180 + 240 + 180 + 180 + 90 + 240 + 360 = 2070
```

Tổng lớn nhất là 2790, vượt khung, nên ta xét "phần cộng thêm" so với 2070; được thêm tối đa 2340 - 2070 = **270 giây**. Bảy dạng có thể tăng: bốn dạng +90 (MC_LISTENING_MULTIPLE, HIGHLIGHT_CORRECT_SUMMARY, MC_LISTENING_SINGLE, SELECT_MISSING_WORD) và ba dạng +120 (FILL_IN_THE_BLANKS_TYPE_IN, HIGHLIGHT_INCORRECT_WORDS, WRITE_FROM_DICTATION). SUMMARIZE_SPOKEN_TEXT cố định.

Đếm các cách chọn tập dạng được cộng thêm với tổng cộng thêm ≤ 270:

| Cộng thêm | Cách chọn                              | Số tổ hợp | Tổng |
| --------- | -------------------------------------- | --------- | ---- |
| 0         | không chọn dạng nào                    | 1         | 2070 |
| 90        | 1 dạng +90                             | 4         | 2160 |
| 120       | 1 dạng +120                            | 3         | 2190 |
| 180       | 2 dạng +90 (chọn 2 trong 4 = 6)        | 6         | 2250 |
| 210       | 1 dạng +90 và 1 dạng +120 (4 × 3 = 12) | 12        | 2280 |
| 240       | 2 dạng +120 (chọn 2 trong 3 = 3)       | 3         | 2310 |
| 270       | 3 dạng +90 (chọn 3 trong 4 = 4)        | 4         | 2340 |

Tổng cộng 1 + 4 + 3 + 6 + 12 + 3 + 4 = **33 tổ hợp**, 7 mức tổng khác nhau (khớp kết quả code: 33 tổ hợp, 7 mức tổng).

Năm tổ hợp đầu trong thứ tự code duyệt (L0 đến L4); các dạng không ghi là giữ số min:

| Tổ hợp        | Khác L0 ở chỗ                                                 | Tổng |
| ------------- | ------------------------------------------------------------- | ---- |
| L0 (toàn min) | không                                                         | 2070 |
| L1            | WRITE_FROM_DICTATION 4 câu                                    | 2190 |
| L2            | HIGHLIGHT_INCORRECT_WORDS 3 câu                               | 2190 |
| L3            | HIGHLIGHT_INCORRECT_WORDS 3 câu và WRITE_FROM_DICTATION 4 câu | 2310 |
| **L4**        | SELECT_MISSING_WORD 2 câu                                     | 2160 |

#### Phần Speaking & Writing (khung 4560 đến 5040)

Tổng nhỏ nhất (mọi dạng lấy min):

```
READ_ALOUD            6 × 70   =  420
REPEAT_SENTENCE      10 × 21   =  210
DESCRIBE_IMAGE        5 × 65   =  325
RE_TELL_LECTURE       2 × 135  =  270
ANSWER_SHORT_QUESTION 5 × 15   =   75
SUMMARIZE_GROUP_DISC. 2 × 216  =  432
RESPOND_TO_SITUATION  2 × 68   =  136
SUMMARIZE_WRITTEN_TEXT 2 × 600 = 1200
WRITE_ESSAY           1 × 1200 = 1200
                       cộng    = 4268
```

Tổng lớn nhất = 4879 (tính tương tự với số max). Khung đòi tối thiểu 4560, nên phải cộng thêm ít nhất 4560 - 4268 = **292 giây** so với toàn min; cộng thêm tối đa 4879 - 4268 = 611 giây. Có 2 × 3 × 2 × 2 × 2 × 2 × 2 = 192 bộ số câu, trong đó **103 bộ** có tổng nằm trong 4560 đến 5040 (tổng nhỏ nhất của các bộ này là 4562, lớn nhất là 4879). Bộ toàn max (tổng 4879) nằm trong khung; bộ toàn min (4268) thì không.

#### Kết quả B.2

| Phần               | Khung       | Số tổ hợp lọt khung | Số mức tổng khác nhau |
| ------------------ | ----------- | ------------------- | --------------------- |
| Speaking & Writing | 4560 - 5040 | 103                 | 90                    |
| Reading            | 1380 - 1800 | 6                   | 3                     |
| Listening          | 1860 - 2340 | 33                  | 7                     |

Nếu một phần không còn tổ hợp nào thì Cách B thất bại ở phần đó (`TIME_FRAME_INFEASIBLE`) và quay về Cách A.

### B.3. Chấm trọng số cho từng tổ hợp

Mục đích: tổ hợp có tổng gần giữa khung dễ được chọn hơn tổ hợp sát mép.

```
giữa khung = (min + max) / 2
nửa rộng   = (max - min) / 2
d          = (tổng - giữa khung) / nửa rộng
weight     = exp(-2 × d²) / (số tổ hợp có cùng tổng)
```

- `d` là độ lệch so với giữa khung, đo bằng đơn vị "nửa rộng": `d = 0` là đúng giữa, `d = ±1` là đúng mép.
- `exp(-2 × d²)` là 1 khi `d = 0` và giảm dần: đúng mép (`d = ±1`) còn `exp(-2) = 0,135335`.
- Chia cho số tổ hợp cùng tổng để mỗi **mức tổng** được tính một "phần" như nhau, bất kể có bao nhiêu cách đạt mức tổng đó.

#### Reading: giữa khung = (1380 + 1800) / 2 = 1590; nửa rộng = (1800 - 1380) / 2 = 210

| Tổng | d = (tổng - 1590) / 210 | d²       | -2 × d²   | exp(-2d²) | Số tổ hợp cùng tổng | Trọng số mỗi tổ hợp |
| ---- | ----------------------- | -------- | --------- | --------- | ------------------- | ------------------- |
| 1680 | 90 / 210 = 0,428571     | 0,183673 | -0,367347 | 0,692569  | 1 (R0)              | 0,692569            |
| 1770 | 180 / 210 = 0,857143    | 0,734694 | -1,469388 | 0,230066  | 2 (R1, R4)          | 0,115033            |
| 1800 | 210 / 210 = 1           | 1        | -2        | 0,135335  | 3 (R2, R3, R5)      | 0,045112            |

Tổng trọng số Reading = 0,692569 + 2 × 0,115033 + 3 × 0,045112 = **1,057971**. Xác suất của từng tổ hợp trong phần = trọng số / 1,057971:

| Tổ hợp   | R0     | R1     | R2    | R3    | R4     | R5    |
| -------- | ------ | ------ | ----- | ----- | ------ | ----- |
| Xác suất | 65,46% | 10,87% | 4,26% | 4,26% | 10,87% | 4,26% |

#### Listening: giữa khung = (1860 + 2340) / 2 = 2100; nửa rộng = (2340 - 1860) / 2 = 240

| Tổng | d = (tổng - 2100) / 240 | exp(-2d²)                | Số tổ hợp cùng tổng | Trọng số mỗi tổ hợp |
| ---- | ----------------------- | ------------------------ | ------------------- | ------------------- |
| 2070 | -30 / 240 = -0,125      | exp(-0,03125) = 0,969233 | 1                   | 0,969233            |
| 2160 | 60 / 240 = 0,25         | exp(-0,125) = 0,882497   | 4                   | 0,220624            |
| 2190 | 90 / 240 = 0,375        | exp(-0,28125) = 0,754840 | 3                   | 0,251613            |
| 2250 | 150 / 240 = 0,625       | exp(-0,78125) = 0,457833 | 6                   | 0,076306            |
| 2280 | 180 / 240 = 0,75        | exp(-1,125) = 0,324652   | 12                  | 0,027054            |
| 2310 | 210 / 240 = 0,875       | exp(-1,53125) = 0,216265 | 3                   | 0,072088            |
| 2340 | 240 / 240 = 1           | exp(-2) = 0,135335       | 4                   | 0,033834            |

Tổng trọng số Listening = **3,740656**. (Cũng chính là tổng của 7 giá trị exp(-2d²) ở cột 3, vì mỗi mức tổng được chia đều cho các tổ hợp của nó.)

#### Speaking & Writing: giữa khung = (4560 + 5040) / 2 = 4800; nửa rộng = (5040 - 4560) / 2 = 240

103 tổ hợp, 90 mức tổng, tổng trọng số = **52,181989**. Thay vì liệt kê hết, xem ba ví dụ (S0 là tổ hợp đầu tiên code duyệt, S102 là tổ hợp cuối, S38 sẽ được chọn ở B.5):

| Tổ hợp          | Tổng | d = (tổng - 4800) / 240 | exp(-2d²)                 | Số tổ hợp cùng tổng | Trọng số |
| --------------- | ---- | ----------------------- | ------------------------- | ------------------- | -------- |
| S0              | 4567 | -233 / 240 = -0,970833  | 0,151824                  | 1                   | 0,151824 |
| S38             | 4726 | -74 / 240 = -0,308333   | exp(-0,190139) = 0,826844 | 1                   | 0,826844 |
| S102 (toàn max) | 4879 | 79 / 240 = 0,329167     | 0,805170                  | 1                   | 0,805170 |

**Kết quả B.3:** mỗi tổ hợp của mỗi phần có một trọng số; tổng trọng số của ba phần là 52,181989 (S&W), 1,057971 (Reading), 3,740656 (Listening).

### B.4. Ghép ba phần lại

Một cách ghép = một tổ hợp S&W + một tổ hợp Reading + một tổ hợp Listening.

- Số cách ghép = 103 × 6 × 33 = **20.394**.
- Tổng thời gian của cách ghép = cộng ba tổng. Trọng số = **nhân** ba trọng số.

Hai luật lọc:

1. **Trần tổng** `totalMaxSeconds` = 8100: loại cách ghép có tổng vượt trần. Nếu _không cách nào_ nằm dưới trần thì **bỏ luật trần** (trần mềm).
2. **Tránh cực trị**: cách ghép mà cả ba phần đều toàn min (hoặc cả ba đều toàn max) bị đặt trọng số 0, miễn là còn lựa chọn khác.

**Áp luật 1 lên template chuẩn.** Tổng nhỏ nhất có thể của một cách ghép:

```
nhỏ nhất của S&W + nhỏ nhất của Reading + nhỏ nhất của Listening
= 4562 + 1680 + 2070 = 8312
```

8312 đã lớn hơn 8100, nên **không có cách ghép nào dưới trần** (code đếm được đúng 0 cách). Vì vậy code bỏ luật trần, và kết quả được ghi `totalCeilingMet = false`. (Lý do: thời gian "tối đa N phút" của PTE được lưu ở cận trên, nên tổng trên giấy vượt trần dù thời gian làm thật vẫn nằm dưới.)

**Áp luật 2.** Một cách ghép là "toàn min" khi cả ba phần đều toàn min; ở đây Speaking & Writing **không có** tổ hợp toàn min trong khung (toàn min là 4268 < 4560). Một cách ghép là "toàn max" khi cả ba phần toàn max; ở đây Reading **không có** tổ hợp toàn max (toàn max là 2220 > 1800) và Listening cũng không. Vậy không cách ghép nào bị đặt về 0; luật 2 không đổi gì.

**Tổng trọng số của cả 20.394 cách ghép** (không cách nào bị loại hay về 0, nên trọng số tổng = tích của ba tổng):

```
52,181989 × 1,057971 × 3,740656 = 206,510495
```

**Kết quả B.4:** 20.394 ứng viên theo thứ tự duyệt (S&W ở vòng ngoài, Reading ở giữa, Listening ở trong cùng), tổng trọng số **206,510495**.

### B.5. Bốc một cách ghép (roulette)

#### Bước 1. Tính `u` từ seed

```
u = Seeds.random(seed).nextDouble()      // gọi đúng một lần
```

`Seeds.random` trộn seed bằng SplitMix64 (để hai seed gần nhau cũng ra số khác hẳn nhau) rồi đưa vào `java.util.Random`. Với `seed = 4629081845126240249`:

| Phép                                               | Kết quả              |
| -------------------------------------------------- | -------------------- |
| z0 = seed + 0x9E3779B97F4A7C15                     | -2416947409260112882 |
| z1 = (z0 ^ (z0 >>> 30)) × 0xBF58476D1CE4E5B9       | 2650108484973457394  |
| z2 = (z1 ^ (z1 >>> 27)) × 0x94D049BB133111EB       | 8545445055167945321  |
| số đưa vào Random = z2 ^ (z2 >>> 31)               | 8545445054847144040  |
| u = `new Random(8545445054847144040).nextDouble()` | **0,2975066**        |

#### Bước 2. Tính điểm rơi

```
target = u × tổng trọng số = 0,2975066 × 206,510495 = 61,438239
```

Hình dung: xếp 20.394 cách ghép thành một thanh dài 206,510495, mỗi cách chiếm một đoạn dài bằng trọng số của nó; `target` là điểm bị "bắn" vào thanh. Chọn cách ghép chứa điểm đó (cách đầu tiên có cộng dồn ≥ target).

#### Bước 3. Tìm cách ghép chứa điểm rơi

Code duyệt thẳng 20.394 cách. Có thể tính nhanh bằng ba tầng, cho cùng kết quả vì trọng số của một cách ghép là tích ba trọng số.

Đặt SR = (tổng trọng số Reading) × (tổng trọng số Listening) = 1,057971 × 3,740656 = **3,957505**. Mỗi tổ hợp S&W chiếm một khối dài `trọng số S&W × SR`.

**Tầng 1: chọn tổ hợp S&W.** Cộng dồn trọng số S&W theo thứ tự rồi nhân SR:

| Tổ hợp S&W                  | Cộng dồn trọng số S&W | × SR      | So với target 61,438239         |
| --------------------------- | --------------------- | --------- | ------------------------------- |
| ... đến S37                 | 15,275122             | 60,451376 | Nhỏ hơn: chưa tới               |
| **S38** (trọng số 0,826844) | 16,101966             | 63,723616 | Lớn hơn hoặc bằng: **chọn S38** |

Phần còn dư trong khối S38 = 61,438239 - 60,451376 = **0,986863**.

**Tầng 2: chọn tổ hợp Reading** trong khối S38. Khối của R0 = (trọng số S38) × (trọng số R0) × (tổng trọng số Listening):

```
0,826844 × 0,692569 × 3,740656 = 0,572647 × 3,740656 = 2,142072
```

2,142072 ≥ 0,986863 nên điểm rơi nằm trong khối của **R0** ngay từ đầu, phần dư vẫn là 0,986863.

**Tầng 3: chọn tổ hợp Listening** trong khối S38 × R0. Mỗi tổ hợp Listening chiếm `0,572647 × trọng số của nó`:

| Tổ hợp Listening | Trọng số | Cộng dồn trọng số | × 0,572647 | So với 0,986863         |
| ---------------- | -------- | ----------------- | ---------- | ----------------------- |
| L0               | 0,969233 | 0,969233          | 0,555028   | Chưa tới                |
| L1               | 0,251613 | 1,220846          | 0,699114   | Chưa tới                |
| L2               | 0,251613 | 1,472460          | 0,843199   | Chưa tới                |
| L3               | 0,072088 | 1,544548          | 0,884481   | Chưa tới                |
| **L4**           | 0,220624 | 1,765172          | 1,010821   | **≥ 0,986863: chọn L4** |

**Kiểm tra bằng cộng dồn phẳng** (đúng như code): cộng dồn ngay trước cách ghép được chọn = 60,451376 + 0,884481 = **61,335857**; trọng số của cách ghép = 0,826844 × 0,692569 × 0,220624 = **0,126340**; cộng dồn sau = 61,335857 + 0,126340 = **61,462197**. Vì 61,335857 < 61,438239 ≤ 61,462197 nên cách ghép được chọn là **S38 + R0 + L4**. Đây cũng là kết quả code trả về (chỉ số [38, 0, 4]).

Cách ghép này có xác suất bị chọn = 0,126340 / 206,510495 = **0,0612%**; nhỏ vì có hơn hai vạn cách ghép, không phải vì nó "xấu". (Riêng từng phần: S38 xác suất 1,58% trong S&W, R0 xác suất 65,46% trong Reading, L4 xác suất 5,90% trong Listening.)

Nếu duyệt hết mà chưa chạm target (sai số làm tròn số thực), code dùng ứng viên có trọng số dương cuối cùng.

#### Bước 4. Đọc ra số câu từng dạng

**Speaking & Writing: tổ hợp S38**

| Dạng                       | Số câu | Giây/câu | Thành tiền (giây) |
| -------------------------- | ------ | -------- | ----------------- |
| READ_ALOUD                 | 6      | 70       | 420               |
| REPEAT_SENTENCE            | 12     | 21       | 252               |
| DESCRIBE_IMAGE             | 6      | 65       | 390               |
| RE_TELL_LECTURE            | 3      | 135      | 405               |
| ANSWER_SHORT_QUESTION      | 5      | 15       | 75                |
| SUMMARIZE_GROUP_DISCUSSION | 3      | 216      | 648               |
| RESPOND_TO_A_SITUATION     | 2      | 68       | 136               |
| SUMMARIZE_WRITTEN_TEXT     | 2      | 600      | 1200              |
| WRITE_ESSAY                | 1      | 1200     | 1200              |
| **Cộng**                   |        |          | **4726**          |

(Kiểm tra: 420 + 252 + 390 + 405 + 75 + 648 + 136 + 1200 + 1200 = 4726, nằm trong 4560 đến 5040.)

**Reading: tổ hợp R0 (toàn min)**

| Dạng                             | Số câu | Giây/câu | Thành tiền |
| -------------------------------- | ------ | -------- | ---------- |
| FILL_IN_THE_BLANKS_DROPDOWN      | 5      | 120      | 600        |
| MC_READING_MULTIPLE              | 2      | 90       | 180        |
| RE_ORDER_PARAGRAPHS              | 2      | 120      | 240        |
| FILL_IN_THE_BLANKS_DRAG_AND_DROP | 4      | 120      | 480        |
| MC_READING_SINGLE                | 2      | 90       | 180        |
| **Cộng**                         |        |          | **1680**   |

**Listening: tổ hợp L4** (toàn min, riêng SELECT_MISSING_WORD lên 2 câu)

| Dạng                       | Số câu | Giây/câu | Thành tiền |
| -------------------------- | ------ | -------- | ---------- |
| SUMMARIZE_SPOKEN_TEXT      | 1      | 600      | 600        |
| MC_LISTENING_MULTIPLE      | 2      | 90       | 180        |
| FILL_IN_THE_BLANKS_TYPE_IN | 2      | 120      | 240        |
| HIGHLIGHT_CORRECT_SUMMARY  | 2      | 90       | 180        |
| MC_LISTENING_SINGLE        | 2      | 90       | 180        |
| SELECT_MISSING_WORD        | 2      | 90       | 180        |
| HIGHLIGHT_INCORRECT_WORDS  | 2      | 120      | 240        |
| WRITE_FROM_DICTATION       | 3      | 120      | 360        |
| **Cộng**                   |        |          | **2160**   |

**Tổng cả đề:** 4726 + 1680 + 2160 = **8566 giây** (142,8 phút), lớn hơn trần 8100 vì trần đã bị bỏ như giải thích ở B.4.

**Seed khác thì ra đề khác.** Hai seed ngẫu nhiên khác chạy cùng template:

| Seed                         | u        | Tổng | S&W  | Reading | Listening |
| ---------------------------- | -------- | ---- | ---- | ------- | --------- |
| 4629081845126240249 (đề này) | 0,297507 | 8566 | 4726 | 1680    | 2160      |
| -7305261129558473121         | 0,794210 | 8519 | 4679 | 1770    | 2070      |
| 2849317502261904487          | 0,453308 | 8527 | 4687 | 1680    | 2160      |

### Kết quả Bước 4

Danh sách `RolledRequirement`, mỗi dạng có số câu cụ thể:

| STT | Dạng                             | Trước (min - max) | Sau (n) |
| --- | -------------------------------- | ----------------- | ------- |
| 1   | PERSONAL_INTRODUCTION            | 1 - 1             | 1       |
| 2   | READ_ALOUD                       | 6 - 7             | 6       |
| 3   | REPEAT_SENTENCE                  | 10 - 12           | 12      |
| 4   | DESCRIBE_IMAGE                   | 5 - 6             | 6       |
| 5   | RE_TELL_LECTURE                  | 2 - 3             | 3       |
| 6   | ANSWER_SHORT_QUESTION            | 5 - 6             | 5       |
| 7   | SUMMARIZE_GROUP_DISCUSSION       | 2 - 3             | 3       |
| 8   | RESPOND_TO_A_SITUATION           | 2 - 3             | 2       |
| 9   | SUMMARIZE_WRITTEN_TEXT           | 2 - 2             | 2       |
| 10  | WRITE_ESSAY                      | 1 - 1             | 1       |
| 11  | FILL_IN_THE_BLANKS_DROPDOWN      | 5 - 6             | 5       |
| 12  | MC_READING_MULTIPLE              | 2 - 3             | 2       |
| 13  | RE_ORDER_PARAGRAPHS              | 2 - 3             | 2       |
| 14  | FILL_IN_THE_BLANKS_DRAG_AND_DROP | 4 - 5             | 4       |
| 15  | MC_READING_SINGLE                | 2 - 3             | 2       |
| 16  | SUMMARIZE_SPOKEN_TEXT            | 1 - 1             | 1       |
| 17  | MC_LISTENING_MULTIPLE            | 2 - 3             | 2       |
| 18  | FILL_IN_THE_BLANKS_TYPE_IN       | 2 - 3             | 2       |
| 19  | HIGHLIGHT_CORRECT_SUMMARY        | 2 - 3             | 2       |
| 20  | MC_LISTENING_SINGLE              | 2 - 3             | 2       |
| 21  | SELECT_MISSING_WORD              | 1 - 2             | 2       |
| 22  | HIGHLIGHT_INCORRECT_WORDS        | 2 - 3             | 2       |
| 23  | WRITE_FROM_DICTATION             | 3 - 4             | 3       |

Tổng số câu: Speaking 38 (1 + 6 + 12 + 6 + 3 + 5 + 3 + 2), Writing 3 (2 + 1), Reading 15 (5 + 2 + 2 + 4 + 2), Listening 16 (1 + 2 + 2 + 2 + 2 + 2 + 2 + 3), cộng **72 câu**.

### Nhánh rẽ: Cách A (không dùng cho lần chạy này)

Nếu session **không** thi đủ 4 kỹ năng (hoặc template không có khung thời gian), mỗi dạng tự chốt số câu độc lập:

```
n = (min == max) ? min : min + new Random(seed ^ taskTypeKey.hashCode()).nextInt(max - min + 1)
```

Ví dụ với cùng seed 4629081845126240249:

| Dạng                        | min - max | hashCode    | seed ^ hashCode      | nextInt(max - min + 1) | n = min + nextInt |
| --------------------------- | --------- | ----------- | -------------------- | ---------------------- | ----------------- |
| READ_ALOUD                  | 6 - 7     | 1226859306  | 4629081846348903635  | nextInt(2) = 0         | 6 + 0 = 6         |
| REPEAT_SENTENCE             | 10 - 12   | -1168345977 | -4629081846139198594 | nextInt(3) = 2         | 10 + 2 = 12       |
| FILL_IN_THE_BLANKS_DROPDOWN | 5 - 6     | 921080549   | 4629081845816034588  | nextInt(2) = 1         | 5 + 1 = 6         |
| MC_READING_SINGLE           | 2 - 3     | -1604251836 | -4629081846509692739 | nextInt(2) = 1         | 2 + 1 = 3         |
| WRITE_FROM_DICTATION        | 3 - 4     | -1479026934 | -4629081846601072397 | nextInt(2) = 1         | 3 + 1 = 4         |

Mỗi dạng có `hashCode` riêng nên mỗi dạng ra kết quả độc lập. Cách A không kiểm soát tổng thời gian.

---

## Bước 5: Kiểm tra kho đủ câu

Với mỗi dạng: đếm số câu đạt điều kiện thi trong kho, so với n của Bước 4. Thiếu thì báo `InsufficientQuestionBankException` kèm danh sách dạng thiếu; không ra đề.

**Ví dụ (đếm thật từ DB):**

| Dạng                             | Cần (n) | Kho có | Kết quả       |
| -------------------------------- | ------- | ------ | ------------- |
| PERSONAL_INTRODUCTION            | 1       | 1      | Đủ (vừa khít) |
| READ_ALOUD                       | 6       | 7      | Đủ            |
| REPEAT_SENTENCE                  | 12      | 12     | Đủ (vừa khít) |
| DESCRIBE_IMAGE                   | 6       | 6      | Đủ (vừa khít) |
| RE_TELL_LECTURE                  | 3       | 3      | Đủ (vừa khít) |
| ANSWER_SHORT_QUESTION            | 5       | 6      | Đủ            |
| SUMMARIZE_GROUP_DISCUSSION       | 3       | 3      | Đủ (vừa khít) |
| RESPOND_TO_A_SITUATION           | 2       | 3      | Đủ            |
| SUMMARIZE_WRITTEN_TEXT           | 2       | 2      | Đủ (vừa khít) |
| WRITE_ESSAY                      | 1       | 1      | Đủ (vừa khít) |
| FILL_IN_THE_BLANKS_DROPDOWN      | 5       | 6      | Đủ            |
| MC_READING_MULTIPLE              | 2       | 3      | Đủ            |
| RE_ORDER_PARAGRAPHS              | 2       | 3      | Đủ            |
| FILL_IN_THE_BLANKS_DRAG_AND_DROP | 4       | 5      | Đủ            |
| MC_READING_SINGLE                | 2       | 3      | Đủ            |
| SUMMARIZE_SPOKEN_TEXT            | 1       | 1      | Đủ (vừa khít) |
| MC_LISTENING_MULTIPLE            | 2       | 3      | Đủ            |
| FILL_IN_THE_BLANKS_TYPE_IN       | 2       | 3      | Đủ            |
| HIGHLIGHT_CORRECT_SUMMARY        | 2       | 3      | Đủ            |
| MC_LISTENING_SINGLE              | 2       | 3      | Đủ            |
| SELECT_MISSING_WORD              | 2       | 2      | Đủ (vừa khít) |
| HIGHLIGHT_INCORRECT_WORDS        | 2       | 3      | Đủ            |
| WRITE_FROM_DICTATION             | 3       | 4      | Đủ            |

Kho nhỏ nên nhiều dạng chỉ vừa đủ: dạng "vừa khít" luôn lấy hết số câu có, Bước 6 chỉ đổi thứ tự chứ không đổi tập câu.

**Kết quả Bước 5:** kho đủ cho cả 23 dạng, giữ nguyên danh sách sang Bước 6.

---

## Bước 6: Bốc câu hỏi cụ thể (dùng seed)

Chỉ lấy câu đã duyệt và được phép dùng cho thi. Thứ tự: 6.1 (ưu tiên câu chưa dùng), rồi 6.3 nếu có tỉ lệ CEFR (lần chạy này có) hoặc 6.2 nếu không.

### 6.1. Ưu tiên câu chưa dùng (nếu host bật)

```
fresh = pool bỏ các câu đã dùng ở đề trước
pool  = fresh.size() >= needed ? fresh : pool
```

Câu mới không đủ thì lấy lại toàn bộ pool; báo cáo của đề ghi số câu lặp.

**Ví dụ:** host không bật tùy chọn này, pool giữ nguyên.

### 6.3. Có tỉ lệ CEFR (lần chạy này đi nhánh này)

Dùng `StratifiedQuestionPicker`, gồm bốn bước nhỏ.

#### (a) Chia chỉ tiêu theo mức CEFR cho từng kỹ năng

```
phần nguyên = floor(số câu của kỹ năng × % / 100)
```

Các câu còn thiếu cho đủ tổng được giao lần lượt cho mức có **phần lẻ** lớn nhất (phần lẻ = số câu × % mod 100); hòa phần lẻ thì mức thấp hơn trước.

**Reading, 15 câu** (tỉ lệ A1 1, A2 1, B1 24, B2 22, C1 29, C2 23):

| Mức | 15 × %        | Phần nguyên | Phần lẻ |
| --- | ------------- | ----------- | ------- |
| A1  | 15 × 1 = 15   | 0           | 15      |
| A2  | 15 × 1 = 15   | 0           | 15      |
| B1  | 15 × 24 = 360 | 3           | 60      |
| B2  | 15 × 22 = 330 | 3           | 30      |
| C1  | 15 × 29 = 435 | 4           | 35      |
| C2  | 15 × 23 = 345 | 3           | 45      |

Tổng phần nguyên = 0 + 0 + 3 + 3 + 4 + 3 = 13, thiếu 2 câu. Phần lẻ lớn nhất: B1 (60) rồi C2 (45), nên B1 và C2 mỗi mức nhận thêm 1. Chỉ tiêu Reading: **B1 = 4, B2 = 3, C1 = 4, C2 = 4** (A1 = A2 = 0), cộng 15.

Các kỹ năng khác tính y hệt:

| Kỹ năng   | Số câu | Cách ra chỉ tiêu                                                                                | Chỉ tiêu (A1 / A2 / B1 / B2 / C1 / C2) |
| --------- | ------ | ----------------------------------------------------------------------------------------------- | -------------------------------------- |
| Speaking  | 38     | nguyên: 0, 0, 9, 8, 11, 8 (tổng 36); thiếu 2 câu: phần lẻ C2 = 74 và A1 = 38 (hòa A2, A1 trước) | 1 / 0 / 9 / 8 / 11 / 9                 |
| Writing   | 3      | nguyên: toàn 0; thiếu 3: phần lẻ C1 = 87, B1 = 72, C2 = 69                                      | 0 / 0 / 1 / 0 / 1 / 1                  |
| Reading   | 15     | như bảng trên                                                                                   | 0 / 0 / 4 / 3 / 4 / 4                  |
| Listening | 16     | nguyên: 0, 0, 3, 3, 4, 3 (tổng 13); thiếu 3: phần lẻ B1 = 84, C2 = 68, C1 = 64                  | 0 / 0 / 4 / 3 / 5 / 4                  |

#### (b) Xáo câu trong từng mức của từng dạng

```
Collections.shuffle(ids, Seeds.random(seed ^ taskType.hashCode() ^ (level.ordinal() * 31L)))
```

Câu chưa được gắn mức CEFR được xáo riêng:

```
Collections.shuffle(none, Seeds.random(seed ^ taskType.hashCode()))
```

**Điều quan trọng với kho hiện tại: cả 86 câu đạt điều kiện thi đều chưa được gắn mức CEFR.** Nghĩa là mọi câu nằm ở nhóm "chưa gắn mức", và các nhóm A1 đến C2 đều rỗng.

**Ví dụ: FILL_IN_THE_BLANKS_DROPDOWN** (kho 6 câu, cần 5):

|                                         | Giá trị                                                    |
| --------------------------------------- | ---------------------------------------------------------- |
| hashCode("FILL_IN_THE_BLANKS_DROPDOWN") | 921080549                                                  |
| seed ^ hashCode                         | 4629081845816034588                                        |
| Danh sách câu (theo public_id tăng dần) | 06351b12, 1bcf461a, 3210b101, 5ccf220c, 6d1acb60, 71f6b50d |
| Sau khi xáo                             | 1bcf461a, 06351b12, 5ccf220c, 6d1acb60, 71f6b50d, 3210b101 |

#### (c) Lấy từng câu một

Mỗi kỹ năng có một **thứ tự hòa** cố định: xáo sáu mức CEFR bằng `Seeds.random(seed ^ skill.hashCode())`. Với seed của lần chạy này:

| Kỹ năng   | hashCode của tên kỹ năng | Thứ tự hòa             |
| --------- | ------------------------ | ---------------------- |
| SPEAKING  | -1352032560              | B1, A2, C1, B2, C2, A1 |
| WRITING   | -1973975876              | C1, B2, B1, A1, C2, A2 |
| READING   | 1798396524               | B2, C2, C1, A1, B1, A2 |
| LISTENING | 1567879323               | C1, B2, A2, A1, C2, B1 |

Duyệt từng dạng (theo thứ tự yêu cầu), từng vị trí cần lấy. Mỗi lần:

1. Lấy các mức còn chỉ tiêu > 0, sắp theo chỉ tiêu còn lại **giảm dần**; bằng nhau thì theo thứ tự hòa.
2. Mức "cần lấy" (`wanted`) là mức **đầu tiên trong danh sách đó mà dạng này còn câu**. Nếu dạng này không còn câu ở bất kỳ mức nào trong danh sách thì `wanted` là mức đứng đầu.
3. Nếu dạng đó có câu ở mức `wanted` thì lấy câu đầu của mức đó; nếu không thì lấy câu thay theo mục (d).
4. Trừ 1 chỉ tiêu của mức `wanted`. Khi mọi chỉ tiêu đã về 0 thì không còn `wanted`, câu thay được tìm quanh mức B2 và không trừ gì.

**Ví dụ: Reading, chỉ tiêu B1 = 4, B2 = 3, C1 = 4, C2 = 4, thứ tự hòa B2, C2, C1, B1:**

| Lần | Dạng        | Chỉ tiêu còn (B1 / B2 / C1 / C2) | Mức cần lấy | Vì sao                                                          | Chỉ tiêu sau  |
| --- | ----------- | -------------------------------- | ----------- | --------------------------------------------------------------- | ------------- |
| 1   | Dropdown    | 4 / 3 / 4 / 4                    | C2          | B1, C1, C2 cùng 4 (nhiều nhất); thứ tự hòa C2 đứng trước C1, B1 | 4 / 3 / 4 / 3 |
| 2   | Dropdown    | 4 / 3 / 4 / 3                    | C1          | B1, C1 cùng 4; C1 đứng trước B1                                 | 4 / 3 / 3 / 3 |
| 3   | Dropdown    | 4 / 3 / 3 / 3                    | B1          | B1 một mình nhiều nhất (4)                                      | 3 / 3 / 3 / 3 |
| 4   | Dropdown    | 3 / 3 / 3 / 3                    | B2          | cả bốn bằng nhau; B2 đứng đầu thứ tự hòa                        | 3 / 2 / 3 / 3 |
| 5   | Dropdown    | 3 / 2 / 3 / 3                    | C2          | C2, C1, B1 cùng 3; C2 đứng trước                                | 3 / 2 / 3 / 2 |
| 6   | MC Multiple | 3 / 2 / 3 / 2                    | C1          | C1, B1 cùng 3; C1 đứng trước                                    | 3 / 2 / 2 / 2 |
| 7   | MC Multiple | 3 / 2 / 2 / 2                    | B1          | B1 một mình nhiều nhất                                          | 2 / 2 / 2 / 2 |
| 8   | Re-order    | 2 / 2 / 2 / 2                    | B2          | bằng nhau; B2 đứng đầu                                          | 2 / 1 / 2 / 2 |
| 9   | Re-order    | 2 / 1 / 2 / 2                    | C2          | C2, C1, B1 cùng 2; C2 đứng trước                                | 2 / 1 / 2 / 1 |
| 10  | Drag&Drop   | 2 / 1 / 2 / 1                    | C1          | C1, B1 cùng 2; C1 đứng trước                                    | 2 / 1 / 1 / 1 |
| 11  | Drag&Drop   | 2 / 1 / 1 / 1                    | B1          | B1 một mình nhiều nhất                                          | 1 / 1 / 1 / 1 |
| 12  | Drag&Drop   | 1 / 1 / 1 / 1                    | B2          | bằng nhau; B2 đứng đầu                                          | 1 / 0 / 1 / 1 |
| 13  | Drag&Drop   | 1 / 0 / 1 / 1                    | C2          | C2, C1, B1 cùng 1; C2 đứng trước                                | 1 / 0 / 1 / 0 |
| 14  | MC Single   | 1 / 0 / 1 / 0                    | C1          | C1, B1 cùng 1; C1 đứng trước                                    | 1 / 0 / 0 / 0 |
| 15  | MC Single   | 1 / 0 / 0 / 0                    | B1          | chỉ còn B1                                                      | 0 / 0 / 0 / 0 |

Chỉ tiêu về 0 sau đúng 15 lần.

#### (d) Khi mức cần lấy mà dạng đó không có câu

Lấy mức gần nhất còn câu (cách đều thì lấy mức thấp hơn); không lấy xuống dưới B1 nếu tỉ lệ nằm trong B1 đến C2; nếu không có mức nào được phép còn câu thì lấy câu chưa gắn mức. Mọi lần lấy mức khác mức cần được ghi vào báo cáo (`fallbacks`).

Nếu cả câu chưa gắn mức cũng hết, dạng đó bị thiếu câu: hệ thống báo lỗi `InsufficientQuestionBankException` (ghi dạng nào cần bao nhiêu, lấy được bao nhiêu) và **không tạo đề**. Ví dụ tỉ lệ nằm trong B1 đến C2, một dạng cần 5 câu mà kho có 3 câu B1 và 10 câu A2: chỉ lấy được 3 câu nên báo thiếu, dù kho có 13 câu.

**Với kho hiện tại, cả 72 lần lấy đều rơi vào nhánh này** (kho không có câu nào gắn mức). Hệ quả thật của lần chạy:

- Câu nào được chọn chỉ phụ thuộc vào thứ tự xáo của nhóm "chưa gắn mức" ở (b): lấy N câu đầu của danh sách đã xáo. Ví dụ Dropdown cần 5 câu nên lấy 5 câu đầu: 1bcf461a, 06351b12, 5ccf220c, 6d1acb60, 71f6b50d (câu 3210b101 bị bỏ).
- Chỉ tiêu CEFR vẫn được trừ dần như bảng ở (c) và được ghi vào báo cáo, nhưng thực tế (`actual`) toàn bộ là `UNCLASSIFIED`: Speaking 38, Writing 3, Reading 15, Listening 16, tổng 72 câu, kèm 72 mục `fallbacks`.
- Muốn tỉ lệ CEFR thật sự có tác dụng thì phải gắn mức CEFR cho các câu trong kho.

### 6.2. Không có tỉ lệ CEFR (nhánh rẽ, không dùng cho lần chạy này)

Nếu tỉ lệ CEFR rỗng, mỗi dạng chỉ xáo cả pool một lần:

```
Collections.shuffle(candidates, new Random(seed ^ taskTypeKey.hashCode() ^ section.name().hashCode()))
```

Lấy N câu đầu, bỏ qua câu đã có trong đề.

### Kết quả Bước 6

Danh sách `PickedItem` có thứ tự theo Bước 3, đủ n câu cho từng dạng:

| Dạng                             | Câu được chọn (8 ký tự đầu của UUID)                                                                                   |
| -------------------------------- | ---------------------------------------------------------------------------------------------------------------------- |
| PERSONAL_INTRODUCTION            | 7539865e                                                                                                               |
| READ_ALOUD                       | 6e991ce2, 6ceeee74, d376facb, b525976c, 078f5bb5, cd720184                                                             |
| REPEAT_SENTENCE                  | 768e71f4, fa81889d, 16544288, 2155c529, 58516a53, 8f532f72, 4c5221b9, 15c9ea8f, 203180fe, f9ab507c, cf32c6d8, 4276d990 |
| DESCRIBE_IMAGE                   | ce55ec1a, 6c75a584, cdac13bc, c7386f5b, b9b3f3e1, 002006b5                                                             |
| RE_TELL_LECTURE                  | 5da44e5f, bd81e06f, d996a239                                                                                           |
| ANSWER_SHORT_QUESTION            | f745a825, 0eeb2a51, 42e99a71, 8270562f, c985ab30                                                                       |
| SUMMARIZE_GROUP_DISCUSSION       | 6075698b, 81def919, 1b802d43                                                                                           |
| RESPOND_TO_A_SITUATION           | ce84f434, 70cd21ac                                                                                                     |
| SUMMARIZE_WRITTEN_TEXT           | d9cf09cb, 3bd959a3                                                                                                     |
| WRITE_ESSAY                      | 5d2251ce                                                                                                               |
| FILL_IN_THE_BLANKS_DROPDOWN      | 1bcf461a, 06351b12, 5ccf220c, 6d1acb60, 71f6b50d                                                                       |
| MC_READING_MULTIPLE              | 98e2174b, b813bae2                                                                                                     |
| RE_ORDER_PARAGRAPHS              | ff741327, 6ffde403                                                                                                     |
| FILL_IN_THE_BLANKS_DRAG_AND_DROP | ff7becd8, 5da596eb, f79c3bc4, 7bfd4817                                                                                 |
| MC_READING_SINGLE                | 7e88d917, 3b96493e                                                                                                     |
| SUMMARIZE_SPOKEN_TEXT            | f60e941f                                                                                                               |
| MC_LISTENING_MULTIPLE            | ed281d46, e1d74f8f                                                                                                     |
| FILL_IN_THE_BLANKS_TYPE_IN       | 612c9bd8, 0df1c05d                                                                                                     |
| HIGHLIGHT_CORRECT_SUMMARY        | e1e8db95, 16058282                                                                                                     |
| MC_LISTENING_SINGLE              | 8ef85b15, 9353e14c                                                                                                     |
| SELECT_MISSING_WORD              | 92e6b2ea, 8ecf7913                                                                                                     |
| HIGHLIGHT_INCORRECT_WORDS        | 099b07df, 078414d6                                                                                                     |
| WRITE_FROM_DICTATION             | 62b23d69, bb06f1c0, be46b441                                                                                           |

Kèm báo cáo CEFR (chỉ tiêu, thực tế, 72 fallback) và số câu lặp so với đề trước.

---

## Bước 7: Lưu đề

- Mỗi câu nhận `orderIndex` tăng dần theo thứ tự của Bước 3 (không xáo thứ tự).
- Đề lưu thành snapshot đóng băng, kèm seed, phiên bản thuật toán, tham chiếu template (`publicId:version`) và báo cáo cách chọn.
- Session chuyển sang READY; mọi thí sinh làm chung đề này.

**Ví dụ:**

| orderIndex | Dạng                             | Số câu |
| ---------- | -------------------------------- | ------ |
| 0          | PERSONAL_INTRODUCTION            | 1      |
| 1 đến 6    | READ_ALOUD                       | 6      |
| 7 đến 18   | REPEAT_SENTENCE                  | 12     |
| 19 đến 24  | DESCRIBE_IMAGE                   | 6      |
| 25 đến 27  | RE_TELL_LECTURE                  | 3      |
| 28 đến 32  | ANSWER_SHORT_QUESTION            | 5      |
| 33 đến 35  | SUMMARIZE_GROUP_DISCUSSION       | 3      |
| 36 đến 37  | RESPOND_TO_A_SITUATION           | 2      |
| 38 đến 39  | SUMMARIZE_WRITTEN_TEXT           | 2      |
| 40         | WRITE_ESSAY                      | 1      |
| 41 đến 45  | FILL_IN_THE_BLANKS_DROPDOWN      | 5      |
| 46 đến 47  | MC_READING_MULTIPLE              | 2      |
| 48 đến 49  | RE_ORDER_PARAGRAPHS              | 2      |
| 50 đến 53  | FILL_IN_THE_BLANKS_DRAG_AND_DROP | 4      |
| 54 đến 55  | MC_READING_SINGLE                | 2      |
| 56         | SUMMARIZE_SPOKEN_TEXT            | 1      |
| 57 đến 58  | MC_LISTENING_MULTIPLE            | 2      |
| 59 đến 60  | FILL_IN_THE_BLANKS_TYPE_IN       | 2      |
| 61 đến 62  | HIGHLIGHT_CORRECT_SUMMARY        | 2      |
| 63 đến 64  | MC_LISTENING_SINGLE              | 2      |
| 65 đến 66  | SELECT_MISSING_WORD              | 2      |
| 67 đến 68  | HIGHLIGHT_INCORRECT_WORDS        | 2      |
| 69 đến 71  | WRITE_FROM_DICTATION             | 3      |

**Kết quả Bước 7:** một đề 72 câu đã đóng băng, gắn với session và seed 4629081845126240249. Gọi tạo đề lần nữa trên session này chỉ trả lại đúng đề này (Bước 0, cổng 3).

---

## Tóm tắt luồng của lần chạy này

| Bước | Vào                     | Ra                                                                                                                                                        |
| ---- | ----------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 0    | Session, request        | Mọi cổng đạt                                                                                                                                              |
| 1    |                         | seed = 4629081845126240249                                                                                                                                |
| 2    | Template chuẩn PTE      | 22 dòng min-max, khung giờ 3 phần, trần 8100, CEFR 1/1/24/22/29/23                                                                                        |
| 3    | Kết quả Bước 2          | 23 `Requirement` có thứ tự (22 + PERSONAL_INTRODUCTION)                                                                                                   |
| 4    | 23 `Requirement` + seed | B.1: giây/câu; B.2: 103 / 6 / 33 tổ hợp; B.3: trọng số; B.4: 20.394 cách ghép, trần bị bỏ; B.5: u = 0,2975066, chọn S38 + R0 + L4, tổng 8566 giây, 72 câu |
| 5    | Số câu từng dạng        | Kho đủ                                                                                                                                                    |
| 6    | Số câu từng dạng + seed | 72 câu cụ thể; kho chưa gắn mức CEFR nên toàn bộ lấy từ nhóm chưa gắn mức                                                                                 |
| 7    | 72 câu                  | Đề READY, `orderIndex` 0 đến 71                                                                                                                           |

---

## Câu hỏi thường gặp khi bảo vệ

### 1. Tổng đề là 8566 giây, vượt trần 8100. Vậy trần có tác dụng gì?

Trần là **trần mềm**. Thuật toán thử lọc các cách ghép theo trần trước. Với template chuẩn, tổng nhỏ nhất của một cách ghép là 4562 + 1680 + 2070 = 8312 giây, đã lớn hơn 8100. Vì vậy không cách nào dưới trần, và hệ thống chủ động bỏ trần thay vì báo lỗi. Kết quả được ghi `totalCeilingMet = false` để truy vết.

Theo chú thích trong code, nguyên nhân là thời gian "tối đa N phút" của từng dạng câu được lưu ở cận trên. Tổng cộng trên giấy vì thế vượt trần, dù thời gian làm thật có thể thấp hơn.

Dù bỏ trần, đề vẫn bị chặn bởi khung của từng phần (Speaking & Writing 4560 đến 5040, Reading 1380 đến 1800, Listening 1860 đến 2340). Tổng tối đa có thể ra là 5040 + 1800 + 2340 = 9180 giây.

**Đã đối chiếu với trang chính thức của Pearson** (pearsonpte.com, mục Test format, đọc ngày 18/12/2026):

| Điều cần kiểm                                          | Pearson ghi                                                                                                              | Khớp với hệ thống?                                                                                                                                      |
| ------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Thời lượng ba phần                                     | Speaking & Writing 76 đến 84 phút; Reading 23 đến 30 phút; Listening 31 đến 39 phút (đều là khoảng, không phải "tối đa") | **Khớp**: 4560 đến 5040, 1380 đến 1800, 1860 đến 2340 giây                                                                                              |
| Summarize Written Text / Essay / Summarize Spoken Text | 10 phút / 20 phút / 10 phút (đây là thời gian giới hạn cho phép)                                                         | **Khớp** với 600 / 1200 / 600 giây trong template. Đây đúng là cận trên, người thi thường dùng ít hơn, nên giải thích "lưu cận trên" của code là hợp lý |
| Thời gian từng câu Reading và Listening                | Pearson ghi "Not applicable", không đưa số cho từng dạng                                                                 | **Không có nguồn Pearson** cho các con số 90 và 120 giây của template; đây là ước lượng của hệ thống                                                    |
| Tổng thời lượng cả bài                                 | Pearson không nêu tổng. Cộng ba khoảng ra khoảng 130 đến 153 phút (do mình cộng, không phải Pearson công bố)             | Trần 8100 giây (135 phút) **không có nguồn Pearson**, nằm trong khoảng cộng được nhưng là lựa chọn của nhóm                                             |

Vì vậy nên nói: "ba khung thời gian lấy đúng theo Pearson; thời gian từng câu Reading/Listening và trần tổng là ước lượng của hệ thống". Không nói trần 8100 hay 90/120 giây là quy định của Pearson.

### 2. Kho chưa gắn mức CEFR thì tỉ lệ CEFR có tác dụng không?

Hiện chưa. Cả 86 câu đạt điều kiện thi đều chưa được gắn mức CEFR. Hệ thống vẫn tính chỉ tiêu theo mức (ví dụ Reading 15 câu ra B1 = 4, B2 = 3, C1 = 4, C2 = 4) và trừ dần trong lúc bốc. Nhưng mỗi lần bốc đều không có câu nào ở mức cần, nên lấy câu chưa gắn mức. Kết quả thực tế toàn bộ là `UNCLASSIFIED`.

Hệ thống **không lỗi** mà chạy theo nhánh dự phòng, và báo cáo ghi rõ 72 lần thay thế. Câu nào được chọn khi đó chỉ phụ thuộc thứ tự xáo theo seed. Muốn tỉ lệ CEFR có tác dụng thì cần gắn mức cho các câu trong kho. Đây là việc dữ liệu, không phải lỗi thuật toán.

**Đã kiểm tra trong code và DB:**

- **Không có chức năng gắn mức CEFR hàng loạt.** Màn sửa câu hỏi có ô chọn mức CEFR, nhưng chỉ sửa **từng câu một**. Các thao tác hàng loạt trong `QuestionController` (`BulkQuestionRequest`) chỉ dành cho gửi duyệt và duyệt, không có thao tác đặt mức CEFR.
- **Hệ thống có luật bắt buộc nhưng dữ liệu hiện có không qua luật đó.** Khi gửi duyệt hoặc xuất bản một câu thuộc kênh thi mà chưa có mức CEFR, hệ thống báo lỗi (`CEFR_LEVEL_REQUIRED`). Nhưng trong DB, cả 87 câu thuộc kênh thi (86 đã duyệt, 1 nháp) đều chưa có mức CEFR. Mình chưa xác định được vì sao chúng lọt qua luật (có thể do được nạp trực tiếp hoặc luật thêm sau); đây là điểm chưa rõ.
- **Câu thuộc kênh luyện tập** (195 câu) cũng chưa có mức CEFR, nhưng không bị luật này chặn.

Vì vậy nên nói: "muốn tỉ lệ CEFR có tác dụng thì cần gắn mức cho các câu thi; hiện phải sửa từng câu, chưa có thao tác hàng loạt".

### 3. PERSONAL_INTRODUCTION có được tính vào thời gian không?

Không. Đây là câu hệ thống tự thêm vào đầu phần Speaking với đúng 1 câu, không nằm trong 22 dòng của template. Cách B chỉ lập kế hoạch thời gian cho 22 dòng đó, nên câu này không tham gia. Đề thật vì vậy luôn có thêm 1 câu này ngoài thời gian đã tính. Trong lần chạy, 72 câu gồm cả câu này.

### 4. Vì sao cách ghép được chọn chỉ có xác suất 0,0612%?

Vì có 20.394 cách ghép nên mỗi cách chỉ chiếm phần rất nhỏ trên thanh trọng số (0,126340 / 206,510495). Đó là tính chất của việc có nhiều lựa chọn, không phải cách ghép đó kém. Tính ba tầng cho thấy: tổ hợp Speaking & Writing được chọn có xác suất 1,58% trong phần của nó, Reading 65,46%, Listening 5,90%.
