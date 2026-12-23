# Kịch bản demo và bảo vệ WF-04 – Luyện tập (Hùng)

Bản học thuộc cho phần **Luyện tập (pte-practice)**. Mọi câu nói, tên nút và con số trong file đều đã đối chiếu với code
pte-practice và pte-api (cập nhật 22/12/2026). **Không nói thêm tính năng nào ngoài file này.** Những điều không được nói
nằm ở Phần F.

Bám theo [Test_Script_WF.md](Test_Script_WF.md), mục WF-04 (DS-04a, DS-04b, DS-04c).

| Phần | Nội dung | Dùng khi |
|---|---|---|
| A | Chuẩn bị | Trước buổi bảo vệ |
| B | Lời thoại đọc thuộc, từng bước (~10 phút) | Lúc demo |
| C | Ngoại lệ DS-04b, DS-04c | Hội đồng yêu cầu |
| D | Bảo vệ thuật toán, có ví dụ tính tay | Hội đồng hỏi "logic/thuật toán là gì" |
| E | Câu hỏi hay gặp và câu trả lời | Phần hỏi đáp |
| F | Không được nói | Học thuộc |
| G | Khi có sự cố | Lúc demo |

---

## A. Chuẩn bị (xong trước 30 phút)

| # | Việc | Xong |
|---|---|---|
| A1 | Backend chạy bản mới nhất. DB có **công thức điểm kỹ năng ACTIVE** (bảng `skill_score_formulas`). Thiếu thì màn kết quả Mock Test báo lỗi 500. | |
| A2 | Có **Score Template** đang kích hoạt và **Mock Test 1** đã dựng. | |
| A3 | Học viên demo thuộc tổ chức **đã mua gói Exam**. Không có gói này thì mọi dạng bài hiện "Không khả dụng". | |
| A4 | Học viên đã đặt **ngày thi** (thẻ "Chuẩn bị cho ngày thi" có số ngày). | |
| A5 | Có sẵn **1 phiên đã bấm "Chấm điểm bằng AI" xong** (Read Aloud và Write Essay), để mở ra khoe kết quả mà không phải chờ AI. | |
| A6 | Có sẵn **1 lượt Mock Test đã nộp và đã chấm AI xong hết** (không còn nhãn Tạm tính). Lượt Mock Test làm trực tiếp phải là **lượt mới**. | |
| A7 | Trình duyệt đã cho phép micro; loa bật; zoom 110–125%; tắt thông báo của hệ điều hành. | |
| A8 | Mở sẵn 3 tab: **tab 1** Trang chủ học viên; **tab 2** trang Xem lại của phiên A5; **tab 3** kết quả Mock Test A6. | |
| A9 | Chạy thử toàn bộ Phần B một lần trên đúng máy demo. | |

---

## B. Lời thoại đọc thuộc

Quy ước: **[Thao tác]** là việc làm trên màn hình; đoạn trích dẫn là câu nói. Thời gian ghi trong ngoặc là thời lượng
gợi ý.

### B0. Mở đầu (30 giây)

> "Em xin trình bày luồng Luyện tập của học viên, ứng với quy trình WF-04.
>
> Mục tiêu của phần này là giúp học viên làm quen với 22 dạng bài của PTE Academic trước khi thi thật. Học viên chỉ luyện
> được khi tổ chức của mình đã mua gói thi. Hệ thống có ba cách luyện: luyện theo từng dạng bài, luyện theo kỹ năng, và
> làm đề thi thử. Câu khách quan được chấm ngay theo luật chấm của Pearson. Câu nói và câu viết thì AI chấm khi học viên
> yêu cầu."

### B1. Đăng nhập và Trang chủ (45 giây) — DS-04a bước 1

**[Thao tác]** Đăng nhập bằng tài khoản học viên → **Trang chủ**.

> "Học viên đăng nhập bằng tài khoản do trung tâm cấp. Trang chủ cho biết số câu hỏi có sẵn, số câu mình đã trả lời, số
> ngày còn lại tới ngày thi mà học viên tự đặt, và các hoạt động gần đây."

Nếu Pip hiện câu "Cố lên nhé, cùng học nào!":

> "Đây là Pip, linh vật của hệ thống. Pip hiện lời động viên, và bấm vào Pip sẽ mở hộp chat hỏi đáp."

### B2. Luyện theo dạng bài và chọn chế độ (1 phút) — DS-04a bước 2

**[Thao tác]** **Luyện kỹ năng** → chỉ vào một dạng bài có vòng tròn tiến độ.

> "Mỗi dạng bài có một vòng tròn cho biết học viên đã làm bao nhiêu câu trên tổng số câu có thể luyện. Khi đã có đủ câu
> được chấm, hệ thống ghi thêm nhận xét **Làm tốt**, **Khá ổn** hoặc **Cần luyện thêm**, để học viên biết nên luyện dạng
> nào. Đây chỉ là gợi ý, không phải điểm."

**[Thao tác]** Bấm dạng **Read Aloud** → mở bảng chọn chế độ.

> "Với dạng nói, học viên chọn một trong hai chế độ. **Tính giờ như thi thật**: đề chỉ phát một lần, đồng hồ chạy qua từng
> bước chuẩn bị rồi ghi âm, và không ghi âm lại được. **Không tính giờ**: học viên được nghe lại đề, nghe lại giọng mình và
> ghi lại bao nhiêu lần tuỳ ý."

### B3. Câu khách quan, chấm ngay (1 phút 30 giây) — DS-04a bước 3

**[Thao tác]** Tab **Kỹ năng Nghe** → **Luyện Nghe** → tới câu **Multiple-choice Listening (Single)** → mở **"Xem gợi ý
trả lời"** → **bấm chọn một đáp án**.

> "Câu hỏi trong phiên được chọn ngẫu nhiên, và câu học viên chưa từng gặp được ưu tiên trước. Gợi ý chỉ hướng dẫn cách
> làm, không lộ đáp án. Với câu một đáp án, học viên chọn xong là hệ thống chấm luôn và đánh dấu đúng sai ngay trên màn
> hình."

**[Thao tác]** Sang câu **nhiều đáp án** hoặc **điền chỗ trống** → chọn → bấm **"Kiểm tra"**.

> "Với câu nhiều đáp án, học viên chọn xong bấm **Kiểm tra**. Hệ thống chấm theo luật của Pearson: chọn đúng một đáp án
> được cộng một, chọn sai bị trừ một, và điểm không bao giờ âm."

### B4. Câu AI chấm (2 phút) — DS-04a bước 4

**[Thao tác]** Tới câu **Summarize Spoken Text** → nghe → viết → **Tiếp theo**.

> "Với dạng nói và viết, câu trả lời được lưu lại nhưng chưa có điểm ngay. AI chỉ chấm khi học viên bấm **Chấm điểm bằng
> AI**. Lý do là để không tốn lượt AI cho những câu học viên chỉ làm thử."

Nếu demo dạng Nói (Read Aloud):

> "Học viên ghi âm ngay trên trình duyệt. Nếu lỡ tải lại trang, bài ghi trên máy này vẫn còn."

**[Thao tác]** Chuyển sang **tab 2** (phiên đã chấm sẵn) → mở câu Read Aloud.

> "Đây là kết quả sau khi AI chấm. Mỗi tiêu chí có điểm theo thang của Pearson. Phần **Vì sao bạn được điểm này** giải
> thích lý do, phần **Gợi ý cải thiện** cho biết cần sửa gì. Với Read Aloud, hệ thống đếm từ: bao nhiêu từ được tính, bao
> nhiêu từ **đọc sai**, **bỏ sót** hoặc **thêm vào** so với đoạn văn gốc."

**[Thao tác]** Mở câu Write Essay trong cùng tab.

> "Với bài luận, AI chấm theo rubric gồm các tiêu chí như ngữ pháp, từ vựng, chính tả và cách tổ chức bài viết, kèm lý do
> và gợi ý cho từng tiêu chí."

### B5. Thoát và vào lại (45 giây) — DS-04a bước 5

**[Thao tác]** Quay lại tab 1 → rời phiên đang làm → **Tiến trình** → mục **Lịch sử** → bấm **Tiếp tục**.

> "Học viên có thể thoát giữa chừng. Phiên chưa xong được giữ lại, và khi vào lại thì học viên tiếp tục đúng câu đang
> dừng. Câu đã trả lời không bị mất."

### B6. Nộp phiên (30 giây) — DS-04a bước 6

**[Thao tác]** Làm tới câu cuối → **Nộp bài**.

> "Nộp xong, phiên chuyển sang trạng thái đã nộp và mở ra màn kết quả. Từ đây học viên bấm Chấm điểm bằng AI cho các câu
> nói, viết còn lại, hoặc xem lại từng câu."

### B7. Đề thi thử – Mock Test (2 phút 30 giây)

**[Thao tác]** **Luyện đề** → **Mock Test 1** → **Bắt đầu**.

> "Đề thi thử có 22 dạng bài, theo thứ tự Nói, Viết, Đọc, Nghe như bài thi thật. Đề được dựng một lần từ Score Template
> mà quản trị viên cấu hình, và câu hỏi được gắn cố định vào đề. Vì vậy mọi học viên làm cùng một đề, và mở lại thì vẫn
> đúng bộ câu đó."

**[Thao tác]** Làm 1 câu → **Bỏ qua** 1 câu → bấm **Trước** quay lại câu vừa bỏ qua.

> "Trong lúc làm đề, hệ thống không hiện đúng sai, giống thi thật. Câu đã bỏ qua thì quay lại làm được. Câu đã nộp thì
> bị khoá."

Nếu tới câu **Re-order** (để khoe):

> "Với câu sắp xếp đoạn văn, nút chỉ chuyển thành nộp bài sau khi học viên kéo thả ít nhất một lần. Chưa đụng gì thì nút
> là **Bỏ qua**, để thứ tự xáo trộn ban đầu không bị nộp nhầm."

⚠️ Không bấm liên tục cho nhanh: câu đã nộp thì bị khoá.

**[Thao tác]** Chuyển sang **tab 3** (lượt Mock Test đã chấm xong).

> "Đây là kết quả lượt thi thử. Hệ thống tính **Điểm tổng thể** và điểm bốn kỹ năng trên thang 10 đến 90, dùng cùng công
> thức điểm kỹ năng với bài thi chính thức. Có ba quy tắc riêng: câu bỏ qua tính 0 điểm; câu AI chưa chấm thì chưa được
> tính và điểm ghi **Tạm tính**; câu chấm lỗi bị loại và được báo số lượng. Đây là điểm tham khảo, không phải điểm chính
> thức."

**[Thao tác]** Bấm ô **Kỹ năng Nói** → danh sách bên trái chỉ còn câu của kỹ năng Nói → bấm một câu.

> "Bấm vào một ô kỹ năng để lọc các câu thuộc kỹ năng đó. Bên phải là đề bài, kể cả âm thanh và hình ảnh của đề, câu trả
> lời của học viên và phần chấm của AI."

Nếu đầu trang có nút **"Chấm lại các câu lỗi"**:

> "Nếu AI chấm lỗi câu nào, học viên bấm một nút để chấm lại tất cả các câu đó. Bài làm không mất."

### B8. Tiến trình (1 phút) — DS-04a bước 7

**[Thao tác]** **Tiến trình**.

> "Trang Tiến trình tổng hợp số phiên, số phiên hoàn thành, số câu đã trả lời và điểm trung bình của các phiên đã kết
> thúc, chia theo kỹ năng. Phần **Lịch sử** lọc được theo **Đang làm**, **Đã nộp** và **Chưa chấm**. Mục **Bài chờ chấm
> điểm** gom các phiên còn câu chưa chấm, để học viên bấm **Chấm điểm** ở một chỗ."

### B9. Kết (20 giây)

> "Tóm lại, luồng Luyện tập cho phép học viên luyện theo dạng bài, theo kỹ năng hoặc làm đề thi thử. Câu khách quan được
> chấm ngay theo luật của Pearson, câu nói và viết do AI chấm khi học viên cần, và đề thi thử cho điểm tổng thể để tham
> khảo. Em xin hết phần demo luyện tập."

---

## C. Ngoại lệ (nếu hội đồng yêu cầu)

| ID | Thao tác | Màn hình hiện | Câu nói |
|---|---|---|---|
| DS-04b | Host tạm ngưng tổ chức → học viên mở Luyện tập | "Tổ chức của bạn đang bị tạm ngưng, liên hệ quản trị viên tổ chức." | "Tổ chức bị tạm ngưng thì học viên không bắt đầu được phiên mới." (Nhớ **kích hoạt lại** tổ chức sau đó.) |
| DS-04c | Làm AI provider lỗi → học viên gửi Read Aloud và bấm chấm → sửa lại provider → **Chấm lại** | Câu chấm lỗi có nút **"Chấm lại"**; bài ghi âm vẫn còn | "AI lỗi thì bài làm không mất. Học viên bấm Chấm lại khi AI hoạt động trở lại. Số lần chấm lại do quản trị viên cấu hình." |

Lưu ý DS-04c: nếu tắt bằng **công tắc chấm AI trong cài đặt admin** (không phải làm provider lỗi), màn hình hiện
"Quản trị viên nền tảng đang tạm tắt chấm điểm bằng AI. Bài làm đã được lưu, hãy chấm lại sau." Thông báo này khác với
trạng thái chấm lỗi. Làm thử trước để biết cách nào ra đúng màn hình cần demo.

---

## D. Bảo vệ thuật toán

Mỗi mục có: **câu trả lời ngắn (đọc thuộc)**, **giải thích**, **ví dụ tính tay** và **câu trả lời khi bị hỏi vặn**.
Đoạn nào thuộc module scoring (Phát) thì ghi rõ: practice chỉ gọi vào, không tự viết lại.

### D1. Chọn câu hỏi cho phiên luyện – Fisher–Yates, ưu tiên câu chưa gặp

Code: `pte-api/.../practice/internal/service/selection/PracticeQuestionPicker.java`

**Câu trả lời ngắn:**
> "Hệ thống chia các câu hỏi đủ điều kiện thành hai nhóm: câu học viên chưa gặp và câu đã gặp. Mỗi nhóm được xáo trộn bằng
> thuật toán Fisher–Yates, rồi lấy nhóm chưa gặp trước. Như vậy học viên gặp hết câu mới rồi mới lặp lại câu cũ, và thứ tự
> câu là ngẫu nhiên đều."

**Giải thích Fisher–Yates:** duyệt từ cuối danh sách về đầu; ở vị trí i, chọn ngẫu nhiên j trong khoảng [0, i] và đổi chỗ
phần tử i với j.
- Độ phức tạp **O(n)**, không cần bộ nhớ phụ.
- Mỗi hoán vị trong n! hoán vị có **xác suất bằng nhau** (1/n!), nên không câu nào bị ưu tiên ngầm.

**Ví dụ:** có 5 câu A B C D E, học viên đã gặp B và D.
1. Nhóm chưa gặp: A C E → xáo trộn → ví dụ E A C.
2. Nhóm đã gặp: B D → xáo trộn → ví dụ D B.
3. Phiên cần 4 câu → lấy E A C D.

**Câu hỏi đủ điều kiện:** đã được duyệt (APPROVED), là phiên bản hiện tại, chưa bị xoá, và được bật cho luyện tập.

**Luyện theo kỹ năng – chia số câu:** tổng số câu chia đều cho các dạng bài, phần dư dồn cho các dạng đầu.
Ví dụ 10 câu cho 3 dạng → 4, 3, 3. 2 câu cho 3 dạng → 1, 1, 0.
(Code: `PracticeQuestionAllocation.java`)

**Khi bị hỏi vặn:**
- *"Sao không dùng `ORDER BY RANDOM()` trong SQL?"*
  > "`RANDOM()` bắt cơ sở dữ liệu sắp xếp cả tập kết quả, và chạy khác nhau giữa Postgres với H2, là cơ sở dữ liệu dùng khi
  > test. Xáo trộn trong Java thì truyền được bộ sinh số ngẫu nhiên có hạt giống cố định, nên test luôn cho cùng kết quả."
- *"Có cá nhân hoá theo điểm yếu không?"*
  > "Hiện tại hệ thống ưu tiên độ phủ, tức là học viên gặp hết đề trước khi lặp lại. Vòng tròn mức độ ở mỗi dạng bài giúp
  > học viên tự chọn dạng cần luyện. Chọn câu tự động theo điểm yếu là hướng phát triển tiếp theo."

### D2. Dựng đề thi thử (Mock Test)

Code: `pte-api/.../practice/internal/service/mocktest/PracticeMockTestService.java`

**Câu trả lời ngắn:**
> "Đề thi thử được dựng một lần từ Score Template đang kích hoạt. Template quy định mỗi dạng bài cần bao nhiêu câu. Hệ
> thống lấy đúng số câu đó từ ngân hàng luyện tập, gắn cố định vào đề, và không câu nào bị dùng ở hai đề."

**Các quy tắc:**
1. **Gắn cố định:** câu hỏi được lưu cùng đề. Mọi học viên làm cùng một đề; ngân hàng có đổi thì đề cũ vẫn giữ nguyên.
2. **Không trùng giữa các đề:** khi dựng đề mới, các câu đã nằm trong đề cũ bị loại ra.
3. **Số đề tối đa** = giá trị nhỏ nhất, trên mọi dạng bài, của (số câu có sẵn ÷ số câu template yêu cầu), lấy phần
   nguyên, và không quá **20 đề**.
4. **Tất cả hoặc không có gì:** nếu một dạng bài thiếu câu, không đề nào được tạo. Lỗi ghi rõ dạng nào đang có bao nhiêu
   trên bao nhiêu câu cần.
5. **Không bao giờ xoá đề** đã có, vì có thể học viên đã làm.
6. **Có khoá** khi đánh số đề, để hai yêu cầu chạy cùng lúc không tạo trùng đề.

**Ví dụ tính số đề:** template cần Read Aloud 2 câu, Write Essay 1 câu. Ngân hàng có Read Aloud 5 câu, Write Essay 3 câu.
→ Read Aloud: 5 ÷ 2 = 2; Write Essay: 3 ÷ 1 = 3 → tối đa **2 đề**.

**Khi bị hỏi vặn:**
- *"Sao không dựng đề ngẫu nhiên mỗi lần học viên bấm làm?"*
  > "Để kết quả các lần làm so sánh được với nhau, và để học viên làm lại đúng đề cũ thì thấy mình tiến bộ hay không. Đề
  > ngẫu nhiên mỗi lần thì điểm hai lần không cùng độ khó."

### D3. Chấm câu khách quan – theo luật của Pearson

Code (module scoring, Phát phụ trách; practice gọi vào): `scoring/internal/service/objective/OptionAnswerScorer.java`,
`ReferenceAnswerScorer.java`. Mọi điểm quy về thang **0–100** rồi mới lưu.

**Câu trả lời ngắn:**
> "Câu khách quan được chấm ngay trên máy chủ theo luật chấm của Pearson, không dùng AI. Câu nhiều đáp án bị trừ điểm khi
> chọn sai, câu sắp xếp đoạn văn được điểm từng phần theo từng cặp đoạn kề nhau đúng, còn Write From Dictation dùng thuật
> toán dãy con chung dài nhất."

| Dạng | Luật chấm | Ví dụ |
|---|---|---|
| Multiple choice một đáp án | Đúng 100, sai 0 | — |
| Multiple choice nhiều đáp án | +1 mỗi đáp án đúng được chọn, −1 mỗi đáp án sai được chọn, **thấp nhất 0**; chia cho số đáp án đúng | Có 2 đáp án đúng. Chọn 2 đúng + 1 sai → (2 − 1) / 2 = **50**. Chọn 1 đúng + 1 sai → 0 → **0** |
| Highlight Incorrect Words | Giống trên: +1 từ sai được bấm đúng, −1 từ bấm nhầm, thấp nhất 0 | — |
| Re-order Paragraphs | +1 cho **mỗi cặp đoạn kề nhau đúng thứ tự** | Thứ tự đúng A B C D E (4 cặp). Học viên xếp B C A D E → cặp B-C đúng, C-A sai, A-D sai, D-E đúng → 2/4 = **50** |
| Fill in the Blanks (kéo thả, dropdown, gõ) | Mỗi chỗ trống đúng được 1 điểm | 4 chỗ trống, đúng 3 → **75** |
| Write From Dictation | **LCS** – dãy con chung dài nhất giữa bài viết và câu gốc; không phân biệt hoa thường, bỏ dấu câu | Gốc: "the students must submit their essays" (6 từ). Học viên viết: "students must submit essays their" → LCS = "students must submit their" (4 từ) → 4/6 ≈ **67** |

**Vì sao LCS cho Write From Dictation:** đếm từ trùng thông thường sẽ cho điểm cả từ viết sai thứ tự hoặc viết lặp. LCS
chỉ đếm các từ giữ đúng thứ tự tương đối, đúng tinh thần chấm của Pearson. Độ phức tạp O(m × n) với m, n là số từ, rất
nhỏ với một câu.

**Khi bị hỏi vặn:**
- *"Sao không so khớp cả chuỗi?"*
  > "So khớp chính xác thì sai một từ là mất hết điểm, không đúng với cách Pearson cho điểm từng phần."
- *"Đáp án lấy ở đâu, có bị đổi sau khi học viên làm không?"*
  > "Khi tạo phiên, hệ thống chụp lại nội dung câu hỏi và bộ đáp án vào từng câu của phiên, chỉ máy chủ giữ đáp án. Quản
  > trị viên có sửa câu hỏi sau đó cũng không làm đổi điểm câu đã nộp."

### D4. Chấm câu Nói (Read Aloud, Repeat Sentence…)

Code (module scoring): `scoring/internal/rubric/speech/ReadAloudContent.java`,
`scoring/internal/vendor/speech/TokenAlignment.java`, `AzureBandMapping.java`.

**Câu trả lời ngắn:**
> "Bài nói được chấm theo ba tiêu chí của Pearson: Content, Pronunciation và Oral Fluency. Azure chuyển giọng nói thành
> chữ và cho điểm phát âm, độ trôi chảy. Content được hệ thống tự đếm bằng cách so khớp từng từ học viên đọc với đoạn văn
> gốc."

**Content – so khớp từ:**
1. Tách đoạn văn gốc và lời nhận dạng được thành các từ, đưa về chữ thường.
2. Bỏ các tiếng ngập ngừng như "uh", "um" (Score Guide trang 16).
3. So khớp hai dãy từ bằng thuật toán giống `difflib.SequenceMatcher` của Python. Code được chuyển từ bản thử nghiệm
   nghiên cứu sang Java để hai bên cho cùng kết quả.
4. Giữa hai đoạn khớp nhau, các từ lệch được ghép thành **đọc sai**; phần thừa ra là **bỏ sót** (thiếu so với gốc) hoặc
   **thêm vào** (thừa so với gốc).
5. **Content = max(0, N − số lỗi)**, với N là số từ của đoạn văn.

**Ví dụ:** đoạn văn 10 từ. Học viên đọc sai 1 từ, bỏ 1 từ, thêm 1 từ → 3 lỗi → Content = 10 − 3 = **7/10**.

**Pronunciation và Oral Fluency:** Azure trả điểm 0–100. Một bảng ngưỡng đổi sang **band 0–5** của Pearson. Oral Fluency
lấy trung bình của điểm fluency và prosody (nếu không có prosody thì chỉ dùng fluency).

⚠️ **Phải nói thật nếu bị hỏi:**
> "Bảng ngưỡng đổi điểm Azure sang band của Pearson là đề xuất của nhóm, chưa được hiệu chỉnh với người chấm thật, và
> trong hệ thống có đánh dấu rõ điều này. Đây là một phép xấp xỉ, không phải phương pháp của Pearson. Vì vậy điểm luyện tập
> chỉ để tham khảo, còn điểm thi chính thức do Examiner xác nhận."

### D5. Chấm câu Viết (Write Essay, Summarize Written Text…)

**Câu trả lời ngắn:**
> "Bài viết được một mô hình ngôn ngữ lớn chấm theo rubric. Mỗi tiêu chí như ngữ pháp, từ vựng, chính tả, cách tổ chức bài
> được chấm riêng, có lý do và gợi ý. Kết quả trả về theo cấu trúc cố định nên hệ thống kiểm tra được trước khi lưu."

**Gắn phiên bản rubric và công thức điểm:**
> "Khi học viên bắt đầu phiên, hệ thống ghi lại phiên bản rubric chấm AI và phiên bản công thức điểm kỹ năng đang áp dụng.
> Chấm muộn hay chấm lại vẫn dùng đúng phiên bản đó, nên quản trị viên đổi rubric cũng không làm thay đổi điểm của lượt
> cũ."

**Giới hạn chấm AI:** quản trị viên cấu hình số lần chấm mỗi phút của một học viên và số lần được chấm lại một câu lỗi.
Thay đổi có hiệu lực ngay, không cần khởi động lại máy chủ.

**Khi bị hỏi vặn:**
- *"AI chấm có đáng tin không?"*
  > "AI chỉ dùng cho luyện tập và chỉ chấm khi học viên yêu cầu. Rubric có phiên bản để kết quả nhất quán. Bài thi chính
  > thức vẫn có Examiner xác nhận điểm."

### D6. Điểm kỹ năng và Điểm tổng thể của Mock Test

Code: `practice/internal/service/mocktest/PracticeScoreEstimator.java`; công thức chung ở `reporting/SkillFormula.java`
(dùng chung cho báo cáo thi chính thức, trình mô phỏng và luyện tập).

**Câu trả lời ngắn:**
> "Mỗi dạng bài có trọng số cho từng kỹ năng, lấy từ Score Template. Điểm một kỹ năng là trung bình có trọng số của điểm
> các dạng bài góp cho kỹ năng đó, đổi sang thang 10 đến 90. Điểm tổng thể là trung bình bốn kỹ năng."

**Công thức (bản 1):**

    Điểm kỹ năng = 10 + 80 × Σ(trọng số × điểm trung bình của dạng bài / 100) / Σ(trọng số)

- Một dạng bài có thể góp cho nhiều kỹ năng. Ví dụ Write From Dictation góp cho cả Nghe và Viết, như bài thi thật.
- **Điểm tổng thể** = trung bình 4 kỹ năng **trước khi làm tròn**, rồi làm tròn một lần. Chỉ tính khi cả 4 kỹ năng đều có
  điểm.

**Ví dụ – Kỹ năng Viết**, trọng số trong template: Write Essay 31, Summarize Written Text 28, Write From Dictation 23,
Summarize Spoken Text 18.

| Dạng | Trọng số | Điểm TB | Trọng số × điểm / 100 |
|---|---|---|---|
| Write Essay | 31 | 60 | 18,6 |
| Summarize Written Text | 28 | 70 | 19,6 |
| Write From Dictation | 23 | 100 | 23,0 |
| Summarize Spoken Text | 18 | 50 | 9,0 |
| **Tổng** | **100** | | **70,2** |

→ 10 + 80 × 70,2 / 100 = 10 + 56,16 = **66**.

**Ba quy tắc riêng của luyện tập (khác thi thật, có chủ đích):**
1. **Câu bỏ qua tính 0.** Nếu không, học viên bỏ qua gần hết đề vẫn được điểm cao.
2. **Câu chờ chấm chưa được tính** (không tính là 0) → điểm ghi **Tạm tính**.
3. **Câu chấm lỗi bị loại** và được báo số lượng.

**Ví dụ quy tắc 2:** Essay, SWT và SST chờ chấm, chỉ có Write From Dictation đúng 100%:
→ 10 + 80 × (23 × 100 / 100) / 23 = **90**. Chấm AI xong thì điểm Viết được tính lại với đủ 4 dạng.

### D7. Mức đánh giá trên từng dạng bài (vòng tròn trong Luyện kỹ năng)

Code: `pte-practice/features/practice/task-ring.ts`, `presentation.ts`, `constants.ts`.

- Vòng tròn = số câu đã làm / số câu có thể luyện của dạng đó.
- Nhận xét chỉ hiện khi đã có **ít nhất 3 câu được chấm** (ít hơn nếu ngân hàng của dạng đó nhỏ), vì 1–2 câu chưa nói lên
  được gì.
- Ngưỡng theo điểm trung bình: **dưới 40** → Cần luyện thêm; **40 đến dưới 70** → Khá ổn; **từ 70** → Làm tốt.
- Chỉ tính các **phiên luyện** (luyện dạng bài, luyện kỹ năng). Câu làm trong **bài thi thử không được tính** vào vòng tròn
  và nhận xét, vì bài thi thử có trang kết quả riêng. Mỗi câu hỏi chỉ lấy **lần chấm mới nhất**.

### D8. Độ tin cậy của phiên luyện (nếu bị hỏi về backend)

- **Chống ghi trùng (idempotency):** mỗi thao tác ghi như nộp câu hay bỏ qua có một khoá riêng. Mạng chập chờn khiến trình
  duyệt gửi lại thì máy chủ trả lại kết quả cũ, không ghi hai lần.
  (Code: `PracticeSessionOperationLedger.java`)
- **Hết hạn phiên:** một tác vụ chạy định kỳ mỗi 60 giây đánh dấu các phiên đã quá hạn là EXPIRED.
  (Code: `PracticeSessionExpirySweeper.java`)
- **Quyền luyện tập do máy chủ quyết định:** máy chủ kiểm tra tổ chức còn hoạt động và có gói Exam, rồi trả kết quả cho
  giao diện. Giao diện chỉ hiển thị theo kết quả đó, không tự quyết.

### D9. Ba câu phải thuộc lòng

1. "Chọn câu: Fisher–Yates O(n), ưu tiên câu chưa gặp, xáo trộn trong code để test lặp lại được."
2. "Chấm khách quan theo luật Pearson: trừ điểm khi chọn sai, điểm từng phần cho Re-order theo cặp kề nhau, LCS cho
   Write From Dictation."
3. "Điểm nói là xấp xỉ, chưa hiệu chỉnh với người chấm thật, nên điểm luyện tập chỉ để tham khảo."

---

## E. Câu hỏi hay gặp

| Câu hỏi | Trả lời |
|---|---|
| Điểm tổng thể Mock Test tính thế nào? | Xem D6. Mỗi kỹ năng: 10 + 80 × Σ(trọng số × điểm TB / 100) / Σ trọng số. Tổng thể là trung bình 4 kỹ năng. Câu bỏ qua tính 0. |
| Bài viết còn chờ chấm mà Kỹ năng Viết đã có điểm (ví dụ 90)? | Kỹ năng Viết lấy điểm từ 4 dạng. Câu chờ chấm **chưa được tính**, không tính là 0, nên lúc này điểm chỉ dựa trên Write From Dictation. Vì vậy điểm ghi **Tạm tính**. Chấm AI xong thì được tính lại. |
| Admin đổi công thức điểm hoặc rubric khi học viên đang làm thì sao? | Khi bắt đầu phiên, hệ thống gắn phiên bản công thức điểm và rubric đang áp dụng vào phiên. Chấm muộn hay chấm lại vẫn dùng đúng phiên bản đó. |
| Sao làm 1/3 câu mà phiên được 100%? | Điểm của **phiên luyện dạng bài** là trung bình các câu đã làm và đã có điểm. Câu bỏ qua chỉ tính 0 trong **Mock Test**. |
| Câu hỏi được chọn thế nào? | Xem D1: Fisher–Yates, câu chưa gặp lên trước. |
| Đề thi thử có đổi mỗi lần mở không? | Không. Đề được dựng một lần từ Score Template, câu hỏi gắn cố định vào đề. |
| Sao AI không tự chấm ngay? | Để không tốn lượt AI cho câu làm thử. Học viên tự bấm "Chấm điểm bằng AI". |
| Tổ chức chỉ mua gói sức chứa học viên thì sao? | Luyện tập vẫn khoá. Phải có gói Exam. |
| Câu hỏi lấy từ đâu? | Admin tạo bằng AI: một mô hình viết đề, một mô hình khác duyệt lại, Kokoro đọc thành giọng nói. Sau đó người duyệt phê duyệt rồi câu mới tới học viên. |
| Điểm luyện tập có giống điểm thi thật không? | Cùng công thức điểm kỹ năng, nhưng chỉ để tham khảo. Điểm chính thức do Examiner xác nhận. |
| Tính giờ và không tính giờ khác gì? | Tính giờ: đề phát một lần, đồng hồ chạy theo từng bước, không ghi âm lại. Không tính giờ: nghe lại đề, ghi âm lại tuỳ ý. |
| Học viên làm dở rồi tắt máy thì sao? | Phiên được giữ lại; vào Tiến trình → Lịch sử → Tiếp tục, làm tiếp đúng câu đang dừng. Phiên quá hạn thì chuyển sang Hết hạn. |
| Mạng chập chờn có làm nộp câu hai lần không? | Không. Mỗi thao tác ghi có khoá chống ghi trùng (D8). |
| AI lỗi thì sao? | Bài làm không mất. Câu chuyển sang trạng thái chấm lỗi, học viên bấm Chấm lại. Mock Test có nút "Chấm lại các câu lỗi". |

---

## F. Không được nói (không có trong hệ thống)

- Pip **không** nhắc lịch luyện hằng ngày. Pip chỉ hiện câu động viên theo chu kỳ và mở hộp chat.
- **Không** có "thuật toán thích ứng" hay "chọn câu theo trình độ". Chọn câu là ngẫu nhiên, ưu tiên câu chưa gặp.
- **Không** nói "chấm giống hệt Pearson". Ngưỡng điểm nói chưa được hiệu chỉnh.
- Câu một đáp án **không** cần bấm nút sau khi chọn.
- Trong Mock Test **không** hiện đúng sai từng câu.
- Đề thi thử **không** sinh lại mỗi lần mở.
- Điểm Mock Test **không** phải điểm chính thức.
- Câu chờ chấm **không** bị tính 0 (chỉ câu bỏ qua mới tính 0).
- Nhãn **Tạm tính** chỉ nằm cạnh Điểm tổng thể, **không** có trên từng ô kỹ năng.
- Nhận xét Làm tốt / Khá ổn / Cần luyện thêm **không** phải điểm.

---

## G. Khi có sự cố

| Sự cố | Xử lý |
|---|---|
| AI chấm lâu hoặc lỗi | Chuyển sang tab 2: "Đây là kết quả của một lần chấm trước đó." |
| Micro không thu | Bỏ câu nói, demo bằng câu viết (Summarize Written Text). |
| Màn kết quả Mock Test báo lỗi 500 | Thiếu công thức điểm kỹ năng. Chuyển sang tab 3 hoặc trang Tiến trình và nói tiếp. |
| Thông báo "Không tải được âm thanh/hình ảnh của đề" | Tải lại trang (F5). Tránh mở câu bằng "Trước" ngay sau khi bỏ qua nhanh. |
| Câu Mock Test bị khoá do lỡ nộp | Câu đã nộp không sửa được. Đi tiếp, hoặc bấm "Làm lại từ đầu" để mở lượt mới. |
| Hội đồng thấy điểm kỹ năng cao bất thường khi còn câu chờ chấm | Chỉ vào nhãn **Tạm tính** và trả lời theo D6, quy tắc 2. |
