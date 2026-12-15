# Kịch bản demo kênh luyện tập (pte-practice)

Dữ liệu demo nằm trên database **local (docker)**. Câu hỏi là bộ câu mẫu ngắn của môi trường local, file nghe dài 3–7 giây; mỗi câu một nội dung, không có bản sao.

## 0. Chuẩn bị

| Việc | Cách làm |
|---|---|
| Làm sạch dữ liệu luyện tập | Chạy lần lượt trong thư mục pte-api: `docker exec -i pte-postgres psql -U pte-db -d pte -v ON_ERROR_STOP=1 < scripts/seed/seed-local-demo-mock-test.sql` (**xoá mọi phiên luyện tập của mọi học viên**), rồi `... < scripts/seed/seed-local-dedupe-practice-bank.sql` (bỏ câu bản sao, chỉ giữ Thi thử 1) |
| **Không khởi động lại backend** sau khi seed | Profile `local-schema` chạy lại `db/dev-seed/060-practice-mock-bank.sql` mỗi lần backend khởi động, file này nhân bản câu trở lại. Lỡ khởi động lại thì chạy lại 2 script trên |
| Micro | Cắm sẵn, cho trình duyệt quyền dùng micro, thử ở màn **Kiểm tra thiết bị** |
| Chế độ làm bài | Luôn chọn **Không tính giờ**: đề nghe tua được, ghi âm dừng lúc nào cũng được, có nút **Nộp bài** sớm |
| Bài viết | Mở sẵn Notepad chứa các đoạn văn ở mục 3 để dán |
| Dự phòng | Làm trọn Thi thử 1 **một lần trước buổi demo** bằng một tài khoản khác và chấm xong, để nếu AI chậm thì mở **Tiến trình → Xem lại** |

Lưu ý: script đã chạy lúc chuẩn bị tài liệu này. Chạy lại ngay trước buổi demo nếu đã luyện thử.

## 1. Kịch bản chính (khoảng 8 phút)

1. **Trang chủ**: chỉ vòng tiến trình quanh icon dạng bài, khối "Chuẩn bị cho ngày thi" và "Hoạt động gần đây".
2. **Luyện kỹ năng → Reading → Multiple Choice, Single Answer**, chọn **5 câu**, Không tính giờ. Làm 2 câu theo đáp án ở mục 3, **Bỏ qua** 1 câu, rồi bấm **Nộp bài** ở góc trên → hộp thoại "Bạn còn N câu chưa làm" → Nộp bài.
3. **Màn kết quả**: thanh thống kê (Đã làm · Đã chấm · Chờ chấm · Chấm lỗi), cột danh sách câu nhóm theo dạng bài, câu bỏ qua chỉ một khung.
4. **Luyện đề → Thi thử 1**, Không tính giờ. Làm theo "Đường ngắn" ở mục 2, rồi **Nộp bài**.
5. Trên màn kết quả thi thử bấm **Chấm điểm bằng AI**. Chờ chấm xong, mở một câu Writing để chỉ **điểm từng tiêu chí kèm lý do**, rồi bấm ô kỹ năng để lọc.
6. **Tiến trình**: dòng lịch sử có icon và vòng tiến trình; mục "Chờ chấm điểm".

## 2. Thi thử 1 (28 câu, đủ 22 dạng bài)

Kho luyện tập local đã bỏ các câu bản sao, nên Thi thử 1 chỉ còn một câu cho mỗi nội dung (ít hơn số câu tối thiểu của Score Template ở vài dạng) và chỉ còn một đề thi thử. Nếu hội đồng hỏi: đề thật dựng đủ số câu tối thiểu từng dạng; đây là kho demo nhỏ.

**Đường ngắn** (khoảng 5 phút): làm các câu đánh dấu ★, bấm **Bỏ qua** các câu còn lại, rồi bấm **Nộp bài** ở góc trên. Câu bỏ qua tính 0 điểm nên Overall sẽ thấp; nói trước với hội đồng đây là quy tắc tính điểm. Làm cả 28 câu mất khoảng 12 phút.

| Câu | Dạng bài | Làm gì | Đáp án / nội dung |
|---|---|---|---|
| 1 ★ | Read Aloud | Đọc đoạn trên màn hình | *Urban gardens give city residents fresh food, cooler streets and a shared space where neighbours can meet.* |
| 2 | Read Aloud | Đọc đoạn trên màn hình | *Remote work has changed how companies hire, because teams can now include people from many different countries.* |
| 3 ★ | Repeat Sentence | Nghe rồi nhắc lại | *Please come to the next seminar properly prepared.* |
| 4 | Repeat Sentence | | *Students must submit their assignments before the deadline.* |
| 5 | Repeat Sentence | | *The library will close early on Friday for maintenance.* |
| 6 | Repeat Sentence | | *Regular exercise improves both physical and mental health.* |
| 7 | Describe Image | Nói theo mẫu ở mục 3 hoặc Bỏ qua | — |
| 8 | Re-tell Lecture | Nhắc lại ý chính | Bài nghe: *Urban gardens give city residents fresh food, cooler streets and a shared space where neighbours can meet.* |
| 9 ★ | Answer Short Question | Nói một từ | **calendar** |
| 10 | Answer Short Question | Nói một từ | **dictionary** |
| 11 | Summarize Group Discussion | Nói 2–3 câu | Cùng nội dung "Urban gardens…" như câu 8 |
| 12 | Respond to a Situation | Nói lời khuyên | Đề: bạn lỡ chuyến xe buýt đi phỏng vấn. Mẫu ở mục 3 |
| 13 ★ | Summarize Written Text | Dán một câu | Mẫu SWT "Urban gardens + Remote work" ở mục 3 |
| 14 ★ | Write Essay | Dán bài | Đề: sống ở thành phố hay nông thôn. Bài mẫu ở mục 3 |
| 15 ★ | Fill in the Blanks (dropdown) | | **popular**, **easy** |
| 16 ★ | MC Reading, Multiple | | *The passage names at least one benefit.* + *The passage mentions a change or risk.* |
| 17 | Re-order Paragraphs | | Researchers first noticed… → They then collected… → The results confirmed… → Finally, they published… |
| 18 | Fill in the Blanks (kéo thả) | | **reduce**, **predictable** |
| 19 | MC Reading, Single | | *It describes a benefit and a challenge of the topic.* |
| 20 | Summarize Spoken Text | Dán 50–70 từ | Mẫu SST ở mục 3 |
| 21 | MC Listening, Multiple | | *There is a schedule change.* + *Listeners should plan ahead.* |
| 22 | Fill in the Blanks (gõ) | | **regular**, **long-term** |
| 23 | Highlight Correct Summary | | *The speaker gives a short notice about a change.* |
| 24 ★ | MC Listening, Single | | *A practical announcement.* |
| 25 | Select Missing Word | | **maintenance** |
| 26 | Highlight Incorrect Words | Bấm 2 từ sai | **open** (đúng là close), **Monday** (đúng là Friday) |
| 27 | Write From Dictation | Gõ lại câu | *The library will close early on Friday for maintenance.* |
| 28 | Write From Dictation | Gõ lại câu | *Regular exercise improves both physical and mental health.* |

## 3. Luyện từng dạng bài

Ở chế độ luyện dạng bài, câu được bốc ngẫu nhiên (câu chưa làm ra trước), nên dưới đây là đáp án của **mọi câu** trong ngân hàng luyện tập local. Chọn **5 câu**, Không tính giờ.

### Speaking

- **Read Aloud**: đọc đúng đoạn văn trên màn hình.
- **Repeat Sentence**: nghe rồi nhắc lại. 15 câu có thể gặp: *Please come to the next seminar properly prepared.* · *Students must submit their assignments before the deadline.* · *The library will close early on Friday for maintenance.* · *Regular exercise improves both physical and mental health.* · *Advertisements are all around us wherever we go, whatever we do.* · *He would yell if he was interrupted while painting.* · *Next time, we'll discuss the influence of the media on public policy.* · và các câu khác; nếu nghe không kịp thì tua lại.
- **Describe Image** (mẫu, nói khoảng 15 giây): *"This chart shows information about several categories. The highest value belongs to the first item, while the lowest appears at the end. Overall, there is a clear difference between the groups, and the chart highlights an important trend."*
- **Re-tell Lecture / Summarize Group Discussion**: nghe đoạn 3 giây rồi nói lại ý chính, ví dụ: *"The speaker said that urban gardens give city residents fresh food, cooler streets and a shared space where neighbours can meet."* (Bài nghe có thể là chủ đề *coral reefs* hoặc *remote work*.)
- **Answer Short Question**: calendar · dictionary · thermometer · instructions · watch · plane · lawyer · source · anonymous.
- **Respond to a Situation** (mẫu): *"Don't worry. Call the company right away, explain what happened and ask if you can start a little later. Then take a taxi so you arrive as soon as possible."*

### Writing

- **Summarize Written Text** (một câu, 5–75 từ):
  - Urban gardens + remote work: *"Urban gardens give city residents fresh food and shared spaces, while remote work lets companies hire people from many different countries."*
  - Coral reefs: *"Coral reefs protect coastlines from storms, but rising ocean temperatures are bleaching them."*
- **Write Essay** (200–300 từ), đề thành phố/nông thôn:

> Many people debate whether it is better to live in a big city or in the countryside. In my view, both places offer clear advantages, but city life suits most young people better.
>
> On the one hand, big cities provide more opportunities. Universities, hospitals and large companies are usually located in urban areas, so residents can study, find jobs and receive medical care more easily. Public transport is also more frequent, which saves time and money. In addition, cities offer a wide range of cultural activities, such as museums, concerts and international restaurants.
>
> On the other hand, the countryside has its own benefits. The air is cleaner, the streets are quieter and the cost of living is often lower. People living in rural areas can enjoy nature, grow their own food and build close relationships with their neighbours. For families with small children or older people who want a peaceful life, the countryside can be the ideal choice.
>
> In conclusion, although the countryside offers a calmer and healthier lifestyle, I believe that big cities are better for most people, especially students and young workers, because they provide more chances to learn, work and develop their careers. The best choice, however, depends on each person's stage of life and personal priorities.

- **Summarize Spoken Text** (50–70 từ): *"The speaker explains that urban gardens bring several benefits to people living in cities. They provide fresh food for residents, help to make the streets cooler during hot weather and create shared spaces where neighbours can meet and build stronger communities. Overall, the lecture suggests that urban gardens are a simple and effective way to improve daily life in modern cities."*
- **Write From Dictation**: *The library will close early on Friday for maintenance.* · *Regular exercise improves both physical and mental health.* · *Students must submit their assignments before the deadline.* · *Please confirm that you have received the textbook.* · *The change of policy will have a great effect on society.* · *The artists and conservative politicians follow their own rules in politics.*

### Reading

- **MC Single**: luôn là *It describes a benefit and a challenge of the topic.*
- **MC Multiple**: luôn là *The passage names at least one benefit.* + *The passage mentions a change or risk.*
- **Re-order Paragraphs**: Researchers first noticed… → They then collected… → The results confirmed… → Finally, they published…
- **Fill in the Blanks (dropdown)**: Public transport → popular, easy · Languages → of becoming, prefer, has had, deal, argue · Animal intelligence → does, across, Instead, followed, rule · Keith Haring → drawn, prolific, at least, whom · Sales teams → precise, involved, rather than, Similarly, bonus · Moving region → motivation, factors, include, congestion, interact · Victoria University → received, played, which, In addition to.
- **Fill in the Blanks (kéo thả)**: Good planning → reduce, predictable · Botswana → suffered, because, remains, continent · Universe centre → collaborate, overlap, discoveries, involve, laboratory · Open Door → specific, rooted, associated, levy · Calendar reform → proposals, regular, acceptance · Thea Proctor → recruits, remained, aspect, limit, varied.

### Listening

- **Summarize Spoken Text**: xem mục Writing.
- **MC Single**: *A practical announcement.* · **MC Multiple**: *There is a schedule change.* + *Listeners should plan ahead.*
- **Fill in the Blanks (gõ)**: regular, long-term.
- **Highlight Correct Summary**: *The speaker gives a short notice about a change.*
- **Select Missing Word**: maintenance.
- **Highlight Incorrect Words**: bấm **open** và **Monday**.
- **Write From Dictation**: xem mục Writing.

## 4. Ý để nói với hội đồng trên màn kết quả

- **Không đạt phải có lý do**: mỗi tiêu chí có điểm và lý do; câu chấm lỗi ghi rõ nguyên nhân (hệ thống bận, bài nộp thiếu dữ liệu…).
- **Luyện tập không có điểm tổng**: chỉ có điểm từng câu. Thi thử mới có Overall ước lượng 10–90, ghi "Tạm tính" khi còn câu chờ chấm; câu bỏ qua tính 0, câu chấm lỗi bị loại.
- **Thi thử cố định**: mỗi đề sinh một lần từ Score Template (số câu tối thiểu của từng dạng) và kho câu luyện tập, mọi học viên làm cùng đề; kho luyện tập tách khỏi kho đề thi thật.
- **Nộp bài**: ở câu cuối nút đổi thành "Nộp bài"; còn câu chưa làm thì hỏi xác nhận; mọi lối nộp đều về một màn kết quả.

## 5. Nếu có sự cố

| Sự cố | Xử lý |
|---|---|
| AI chấm lâu | Mở bài dự phòng đã chấm sẵn ở Tiến trình |
| Màn "Phiên này đã bị thay đổi ở một tab khác" | Đóng tab trùng, F5; bài đã lưu vẫn còn |
| Micro không nhận | Bỏ qua câu nói, demo câu viết và trắc nghiệm |
| Cần làm lại từ đầu | Chạy lại script ở mục 0 |
