# Đề xuất rút gọn chú thích hình và bảng (Report 1–7)

Ngày: 13/12/2026. Trạng thái: **đã áp vào Report 1, 2, 3, 4, 6, 7 (Hung duyệt 13/12/2026)**.

## Vì sao đổi

- Mẫu được duyệt chỉ ghi tên hình, ví dụ "Figure 20. Sign In Sequence Diagram", không có tiền tố lặp lại.
- Ở report của mình, 157 chú thích trong mục Screen layout đều mở đầu bằng "Screen layout:". Tiêu đề mục đã nói rõ đó là màn hình, nên tiền tố này chỉ làm List of Figures dài và khó dò.
- Nhiều chú thích còn kèm phần giải thích dài, không có chỗ cho dấu chấm dẫn và số trang.
- Dấu phân cách lẫn lộn ("Figure 1.1." / "Figure 3.1.1 -" / "Table 1.1:"), nên List of Figures và List of Tables trông không đều.

## Quy tắc đề xuất

1. Thống nhất dạng `Figure <số> - <tên>` và `Table <số> - <tên>`, không có dấu chấm cuối.
2. **Màn hình:** bỏ "Screen layout:". Giữ phần trong ngoặc như "(organization web)" hay "(Proctor)" vì nó phân biệt các màn hình cùng tên.
3. **Class / Sequence diagram:** đưa loại sơ đồ ra sau, trong ngoặc, để tên chức năng đứng đầu cho dễ dò. Vẫn giữ loại sơ đồ vì class và sequence nằm xen nhau trong cùng một mục.
   - `Class diagram: Add a Student to a class` → `Add a Student to a class (class diagram)`
   - `Sequence diagram: Reset a forgotten password - Open the link…` → `Reset a forgotten password: open the link… (sequence diagram)`
4. **Bảng Class Specifications:** làm tương tự, `Class Specifications – X` → `X (class specifications)`.
5. **Use case diagram:** bỏ số thứ tự lặp lại, `Use case diagram 1: Platform operations` → `Platform operations use case diagram`.
6. **Chú thích quá dài:** chỉ giữ tên, phần giải thích để ở đoạn văn phía trên hình. Ví dụ `Main flows of the platform (registration and onboarding, …)` → `Main flows of the platform`.
7. **Không đổi:**
   - Số hình và số bảng, nên các chỗ dẫn chiếu "Figure 3.3.27" trong đoạn văn vẫn đúng.
   - Câu trong đoạn văn bắt đầu bằng "Figure x shows…".
   - Chữ "Screen layout:" ở dòng gạch đầu dòng của từng chức năng (đó là nhãn mục, không phải chú thích hình).

## Bản thử

Đã áp các quy tắc trên vào **bản sao** của Report 1, 2, 3, 4, 6 và 7, rồi cập nhật lại List of Figures và List of Tables. File thật trong `defense/Report` chưa bị đổi. Bản sao nằm ở thư mục `caption-trial` trong scratchpad của phiên làm việc.

Số chú thích được đổi: R1 1, R2 5, R3 167, R4 131, R6 20, R7 322.

## Danh sách đầy đủ (theo Report 7, các report khác có cùng tên, chỉ khác số)

### A. Bỏ "Screen layout:" — 157 chú thích

| Hiện tại | Đề xuất |
|---|---|
| Figure 3.3.5 - Screen layout: Login (platform administration web) | Figure 3.3.5 - Login (platform administration web) |
| Figure 3.3.6 - Screen layout: Login (organization web) | Figure 3.3.6 - Login (organization web) |
| Figure 3.3.7 - Screen layout: Profile (organization web) | Figure 3.3.7 - Profile (organization web) |
| Figure 3.3.8 - Screen layout: Register organization (organization web) | Figure 3.3.8 - Register organization (organization web) |
| Figure 3.3.9 - Screen layout: Applications (platform administration web) | Figure 3.3.9 - Applications (platform administration web) |
| Figure 3.3.10 - Screen layout: Application detail (platform administration web) | Figure 3.3.10 - Application detail (platform administration web) |
| Figure 3.3.11 - Screen layout: Platform settings, System parameters | Figure 3.3.11 - Platform settings, System parameters |
| Figure 3.3.12 - Screen layout: Platform settings, Application questions | Figure 3.3.12 - Platform settings, Application questions |
| Figure 3.3.13 - Screen layout: AI overview, AI features and models | Figure 3.3.13 - AI overview, AI features and models |
| Figure 3.3.14 - Screen layout: AI overview, AI providers | Figure 3.3.14 - AI overview, AI providers |
| Figure 3.3.15 - Screen layout: Plan catalog | Figure 3.3.15 - Plan catalog |
| Figure 3.3.16 - Screen layout: Create plan | Figure 3.3.16 - Create plan |
| Figure 3.3.17 - Screen layout: Edit plan | Figure 3.3.17 - Edit plan |
| Figure 3.3.18 - Screen layout: Tenants | Figure 3.3.18 - Tenants |
| Figure 3.3.19 - Screen layout: Add tenant | Figure 3.3.19 - Add tenant |
| Figure 3.3.20 - Screen layout: Tenant detail, Tenant information | Figure 3.3.20 - Tenant detail, Tenant information |
| Figure 3.3.21 - Screen layout: Tenant detail, Administrator information | Figure 3.3.21 - Tenant detail, Administrator information |
| Figure 3.3.22 - Screen layout: Quota history of a tenant | Figure 3.3.22 - Quota history of a tenant |
| Figure 3.3.23 - Screen layout: Confirm suspension of a tenant | Figure 3.3.23 - Confirm suspension of a tenant |
| Figure 3.3.24 - Screen layout: Platform overview of the Platform Manager | Figure 3.3.24 - Platform overview of the Platform Manager |
| Figure 3.3.25 - Screen layout: Create PTE question | Figure 3.3.25 - Create PTE question |
| Figure 3.3.26 - Screen layout: Edit question | Figure 3.3.26 - Edit question |
| Figure 3.3.27 - Screen layout: Question Bank | Figure 3.3.27 - Question Bank |
| Figure 3.3.28 - Screen layout: Question detail, Read Aloud | Figure 3.3.28 - Question detail, Read Aloud |
| Figure 3.3.29 - Screen layout: Question detail, Multiple-choice Reading (Single) | Figure 3.3.29 - Question detail, Multiple-choice Reading (Single) |
| Figure 3.3.30 - Screen layout: Content Hub, Approval workflow (Academic Manager) | Figure 3.3.30 - Content Hub, Approval workflow (Academic Manager) |
| Figure 3.3.31 - Screen layout: Overview of the Academic Staff | Figure 3.3.31 - Overview of the Academic Staff |
| Figure 3.3.32 - Screen layout: Content Hub, Coverage map | Figure 3.3.32 - Content Hub, Coverage map |
| Figure 3.3.33 - Screen layout: Content Hub, Compose question | Figure 3.3.33 - Content Hub, Compose question |
| Figure 3.3.34 - Screen layout: Task Type Catalog | Figure 3.3.34 - Task Type Catalog |
| Figure 3.3.35 - Screen layout: Create task type | Figure 3.3.35 - Create task type |
| Figure 3.3.36 - Screen layout: Overview of the Academic Manager | Figure 3.3.36 - Overview of the Academic Manager |
| Figure 3.3.37 - Screen layout: Scoring criteria, rubric versions | Figure 3.3.37 - Scoring criteria, rubric versions |
| Figure 3.3.38 - Screen layout: Rubric version detail | Figure 3.3.38 - Rubric version detail |
| Figure 3.3.39 - Screen layout: Rubric of one task type, Read Aloud | Figure 3.3.39 - Rubric of one task type, Read Aloud |
| Figure 3.3.40 - Screen layout: Rubric of one task type, Write Essay | Figure 3.3.40 - Rubric of one task type, Write Essay |
| Figure 3.3.41 - Screen layout: Rubric draft: traits, levels and weights | Figure 3.3.41 - Rubric draft: traits, levels and weights |
| Figure 3.3.42 - Screen layout: Try scoring (scoring simulator) | Figure 3.3.42 - Try scoring (scoring simulator) |
| Figure 3.3.43 - Screen layout: Rubric versions with a draft and the active version | Figure 3.3.43 - Rubric versions with a draft and the active version |
| Figure 3.3.44 - Screen layout: Plans & billing (organization web) | Figure 3.3.44 - Plans & billing (organization web) |
| Figure 3.3.45 - Screen layout: Transaction history (organization web) | Figure 3.3.45 - Transaction history (organization web) |
| Figure 3.3.46 - Screen layout: License codes | Figure 3.3.46 - License codes |
| Figure 3.3.47 - Screen layout: Grant package, step 1: Organization | Figure 3.3.47 - Grant package, step 1: Organization |
| Figure 3.3.48 - Screen layout: Grant package, step 2: Details | Figure 3.3.48 - Grant package, step 2: Details |
| Figure 3.3.49 - Screen layout: Grant package, step 3: Confirm | Figure 3.3.49 - Grant package, step 3: Confirm |
| Figure 3.3.50 - Screen layout: Lookup activation code | Figure 3.3.50 - Lookup activation code |
| Figure 3.3.51 - Screen layout: Revoke license code | Figure 3.3.51 - Revoke license code |
| Figure 3.3.52 - Screen layout: Student capacity (organization web) | Figure 3.3.52 - Student capacity (organization web) |
| Figure 3.3.53 - Screen layout: Learners (organization web) | Figure 3.3.53 - Learners (organization web) |
| Figure 3.3.54 - Screen layout: Exam Staff (organization web) | Figure 3.3.54 - Exam Staff (organization web) |
| Figure 3.3.55 - Screen layout: Add students / Import students (modal) | Figure 3.3.55 - Add students / Import students (modal) |
| Figure 3.3.56 - Screen layout: Program list (organization web) | Figure 3.3.56 - Program list (organization web) |
| Figure 3.3.57 - Screen layout: Class list (organization web) | Figure 3.3.57 - Class list (organization web) |
| Figure 3.3.58 - Screen layout: Program detail (organization web) | Figure 3.3.58 - Program detail (organization web) |
| Figure 3.3.59 - Screen layout: Exams (organization web) | Figure 3.3.59 - Exams (organization web) |
| Figure 3.3.60 - Screen layout: Create exam, step 1: Exam details | Figure 3.3.60 - Create exam, step 1: Exam details |
| Figure 3.3.61 - Screen layout: Create exam, step 2: Schedule & policy | Figure 3.3.61 - Create exam, step 2: Schedule & policy |
| Figure 3.3.62 - Screen layout: Create exam, step 3: Participants, Students | Figure 3.3.62 - Create exam, step 3: Participants, Students |
| Figure 3.3.63 - Screen layout: Create exam wizard, step 2: Schedule & policy with validation messages | Figure 3.3.63 - Create exam wizard, step 2: Schedule & policy with validation messages |
| Figure 3.3.64 - Screen layout: Create exam, step 4: Review & create | Figure 3.3.64 - Create exam, step 4: Review & create |
| Figure 3.3.65 - Screen layout: Exam detail, Overview | Figure 3.3.65 - Exam detail, Overview |
| Figure 3.3.66 - Screen layout: Exam detail, Questions | Figure 3.3.66 - Exam detail, Questions |
| Figure 3.3.67 - Screen layout: Exam detail, Participants & proctors | Figure 3.3.67 - Exam detail, Participants & proctors |
| Figure 3.3.68 - Screen layout: Create exam, step 3: Participants, Proctors | Figure 3.3.68 - Create exam, step 3: Participants, Proctors |
| Figure 3.3.69 - Screen layout: Exam detail, Examiner assignments | Figure 3.3.69 - Exam detail, Examiner assignments |
| Figure 3.3.70 - Screen layout: Exam client, Sign in (Windows exam app) | Figure 3.3.70 - Exam client, Sign in (Windows exam app) |
| Figure 3.3.71 - Screen layout: Exam client, Student not checked in yet | Figure 3.3.71 - Exam client, Student not checked in yet |
| Figure 3.3.72 - Screen layout: Exam client, Device check | Figure 3.3.72 - Exam client, Device check |
| Figure 3.3.73 - Screen layout: Exam client, Microphone test recording | Figure 3.3.73 - Exam client, Microphone test recording |
| Figure 3.3.74 - Screen layout: Exam client, Device check completed | Figure 3.3.74 - Exam client, Device check completed |
| Figure 3.3.75 - Screen layout: Exam client, Personal Introduction, preparation | Figure 3.3.75 - Exam client, Personal Introduction, preparation |
| Figure 3.3.76 - Screen layout: Exam client, Personal Introduction, recording | Figure 3.3.76 - Exam client, Personal Introduction, recording |
| Figure 3.3.77 - Screen layout: Exam client, Read Aloud | Figure 3.3.77 - Exam client, Read Aloud |
| Figure 3.3.78 - Screen layout: Exam client, Repeat Sentence | Figure 3.3.78 - Exam client, Repeat Sentence |
| Figure 3.3.79 - Screen layout: Exam client, Describe Image | Figure 3.3.79 - Exam client, Describe Image |
| Figure 3.3.80 - Screen layout: Exam client, Retell Lecture | Figure 3.3.80 - Exam client, Retell Lecture |
| Figure 3.3.81 - Screen layout: Exam client, Answer Short Question | Figure 3.3.81 - Exam client, Answer Short Question |
| Figure 3.3.82 - Screen layout: Exam client, Summarize Group Discussion | Figure 3.3.82 - Exam client, Summarize Group Discussion |
| Figure 3.3.83 - Screen layout: Exam client, Respond to a Situation | Figure 3.3.83 - Exam client, Respond to a Situation |
| Figure 3.3.84 - Screen layout: Exam client, Summarize Written Text | Figure 3.3.84 - Exam client, Summarize Written Text |
| Figure 3.3.85 - Screen layout: Exam client, Write Essay | Figure 3.3.85 - Exam client, Write Essay |
| Figure 3.3.86 - Screen layout: Exam client, Reading & Writing Fill in the Blanks, drop-down open | Figure 3.3.86 - Exam client, Reading & Writing Fill in the Blanks, drop-down open |
| Figure 3.3.87 - Screen layout: Exam client, Reading & Writing Fill in the Blanks | Figure 3.3.87 - Exam client, Reading & Writing Fill in the Blanks |
| Figure 3.3.88 - Screen layout: Exam client, Multiple Choice (Multiple), Reading | Figure 3.3.88 - Exam client, Multiple Choice (Multiple), Reading |
| Figure 3.3.89 - Screen layout: Exam client, Re-order Paragraphs | Figure 3.3.89 - Exam client, Re-order Paragraphs |
| Figure 3.3.90 - Screen layout: Exam client, Reading Fill in the Blanks (drag and drop) | Figure 3.3.90 - Exam client, Reading Fill in the Blanks (drag and drop) |
| Figure 3.3.91 - Screen layout: Exam client, Multiple Choice (Single), Reading | Figure 3.3.91 - Exam client, Multiple Choice (Single), Reading |
| Figure 3.3.92 - Screen layout: Exam client, Summarize Spoken Text | Figure 3.3.92 - Exam client, Summarize Spoken Text |
| Figure 3.3.93 - Screen layout: Exam client, Multiple Choice (Multiple), Listening | Figure 3.3.93 - Exam client, Multiple Choice (Multiple), Listening |
| Figure 3.3.94 - Screen layout: Exam client, Listening Fill in the Blanks | Figure 3.3.94 - Exam client, Listening Fill in the Blanks |
| Figure 3.3.95 - Screen layout: Exam client, Highlight Correct Summary | Figure 3.3.95 - Exam client, Highlight Correct Summary |
| Figure 3.3.96 - Screen layout: Exam client, Multiple Choice (Single), Listening | Figure 3.3.96 - Exam client, Multiple Choice (Single), Listening |
| Figure 3.3.97 - Screen layout: Exam client, Select Missing Word | Figure 3.3.97 - Exam client, Select Missing Word |
| Figure 3.3.98 - Screen layout: Exam client, Highlight Incorrect Words | Figure 3.3.98 - Exam client, Highlight Incorrect Words |
| Figure 3.3.99 - Screen layout: Exam client, Write from Dictation | Figure 3.3.99 - Exam client, Write from Dictation |
| Figure 3.3.100 - Screen layout: Exam client, recorded response still uploading | Figure 3.3.100 - Exam client, recorded response still uploading |
| Figure 3.3.101 - Screen layout: Exam client, Confirm finishing the exam | Figure 3.3.101 - Exam client, Confirm finishing the exam |
| Figure 3.3.102 - Screen layout: Session page of the Proctor, attendance list with Force submit (organization web) | Figure 3.3.102 - Session page of the Proctor, attendance list with Force submit (organization web) |
| Figure 3.3.103 - Screen layout: Exam detail, Attendance (Host) | Figure 3.3.103 - Exam detail, Attendance (Host) |
| Figure 3.3.104 - Screen layout: Proctor overview | Figure 3.3.104 - Proctor overview |
| Figure 3.3.105 - Screen layout: Assigned exam sessions (Proctor) | Figure 3.3.105 - Assigned exam sessions (Proctor) |
| Figure 3.3.106 - Screen layout: Session detail, Attendance (Proctor) | Figure 3.3.106 - Session detail, Attendance (Proctor) |
| Figure 3.3.107 - Screen layout: Attendance actions of a Student | Figure 3.3.107 - Attendance actions of a Student |
| Figure 3.3.108 - Screen layout: Confirm attendance change | Figure 3.3.108 - Confirm attendance change |
| Figure 3.3.109 - Screen layout: Attendance after marking a Student present | Figure 3.3.109 - Attendance after marking a Student present |
| Figure 3.3.110 - Screen layout: Exam detail, Incidents (Host) | Figure 3.3.110 - Exam detail, Incidents (Host) |
| Figure 3.3.111 - Screen layout: Report a new exam-room incident (Proctor) | Figure 3.3.111 - Report a new exam-room incident (Proctor) |
| Figure 3.3.112 - Screen layout: Session detail, Incidents (Proctor) | Figure 3.3.112 - Session detail, Incidents (Proctor) |
| Figure 3.3.113 - Screen layout: Incident list with the new report | Figure 3.3.113 - Incident list with the new report |
| Figure 3.3.114 - Screen layout: Marking overview (Examiner) | Figure 3.3.114 - Marking overview (Examiner) |
| Figure 3.3.115 - Screen layout: Marking queue | Figure 3.3.115 - Marking queue |
| Figure 3.3.116 - Screen layout: Attempts of one exam in the marking queue | Figure 3.3.116 - Attempts of one exam in the marking queue |
| Figure 3.3.117 - Screen layout: Question list of an attempt | Figure 3.3.117 - Question list of an attempt |
| Figure 3.3.118 - Screen layout: Marking screen, question and Student response | Figure 3.3.118 - Marking screen, question and Student response |
| Figure 3.3.119 - Screen layout: Marking screen, rubric traits and the AI reference after blind marking | Figure 3.3.119 - Marking screen, rubric traits and the AI reference after blind marking |
| Figure 3.3.120 - Screen layout: Marking screen, why the AI gave this score | Figure 3.3.120 - Marking screen, why the AI gave this score |
| Figure 3.3.121 - Screen layout: Marking screen, numeric score of Answer Short Question | Figure 3.3.121 - Marking screen, numeric score of Answer Short Question |
| Figure 3.3.122 - Screen layout: Marking screen, reason for a different band and Examiner feedback | Figure 3.3.122 - Marking screen, reason for a different band and Examiner feedback |
| Figure 3.3.123 - Screen layout: Grading History & Audit | Figure 3.3.123 - Grading History & Audit |
| Figure 3.3.124 - Screen layout: Confirm attempt finalization | Figure 3.3.124 - Confirm attempt finalization |
| Figure 3.3.125 - Screen layout: Attempt completed after finalization | Figure 3.3.125 - Attempt completed after finalization |
| Figure 3.3.126 - Screen layout: Score explanation of an attempt (Host) | Figure 3.3.126 - Score explanation of an attempt (Host) |
| Figure 3.3.127 - Screen layout: Exam detail, Submissions | Figure 3.3.127 - Exam detail, Submissions |
| Figure 3.3.128 - Screen layout: Submitted answers and score summary of one Student | Figure 3.3.128 - Submitted answers and score summary of one Student |
| Figure 3.3.129 - Screen layout: Publication blocked until the required scores are ready | Figure 3.3.129 - Publication blocked until the required scores are ready |
| Figure 3.3.130 - Screen layout: Platform overview (Platform Admin) | Figure 3.3.130 - Platform overview (Platform Admin) |
| Figure 3.3.131 - Screen layout: Host dashboard | Figure 3.3.131 - Host dashboard |
| Figure 3.3.132 - Screen layout: Sign in (practice web) | Figure 3.3.132 - Sign in (practice web) |
| Figure 3.3.133 - Screen layout: Practice home | Figure 3.3.133 - Practice home |
| Figure 3.3.134 - Screen layout: Practice by task type | Figure 3.3.134 - Practice by task type |
| Figure 3.3.135 - Screen layout: Skill practice | Figure 3.3.135 - Skill practice |
| Figure 3.3.136 - Screen layout: Practice tests | Figure 3.3.136 - Practice tests |
| Figure 3.3.137 - Screen layout: Practice session, Summarize Written Text | Figure 3.3.137 - Practice session, Summarize Written Text |
| Figure 3.3.138 - Screen layout: Practice session, Describe Image | Figure 3.3.138 - Practice session, Describe Image |
| Figure 3.3.139 - Screen layout: Practice session, typed response | Figure 3.3.139 - Practice session, typed response |
| Figure 3.3.140 - Screen layout: Confirm submitting the practice session | Figure 3.3.140 - Confirm submitting the practice session |
| Figure 3.3.141 - Screen layout: Your answers before AI scoring | Figure 3.3.141 - Your answers before AI scoring |
| Figure 3.3.142 - Screen layout: AI scoring result, Summarize Written Text | Figure 3.3.142 - AI scoring result, Summarize Written Text |
| Figure 3.3.143 - Screen layout: Why you got this score | Figure 3.3.143 - Why you got this score |
| Figure 3.3.144 - Screen layout: Progress | Figure 3.3.144 - Progress |
| Figure 3.3.145 - Screen layout: AI assistant panel in a practice session | Figure 3.3.145 - AI assistant panel in a practice session |
| Figure 3.3.146 - Screen layout: AI overview, Chatbot usage | Figure 3.3.146 - AI overview, Chatbot usage |
| Figure 3.3.147 - Screen layout: Support Tickets (organization web) | Figure 3.3.147 - Support Tickets (organization web) |
| Figure 3.3.148 - Screen layout: Support Tickets (platform administration web) | Figure 3.3.148 - Support Tickets (platform administration web) |
| Figure 3.3.149 - Screen layout: Announcements | Figure 3.3.149 - Announcements |
| Figure 3.3.150 - Screen layout: New announcement | Figure 3.3.150 - New announcement |
| Figure 3.3.151 - Screen layout: Notifications from the bell icon | Figure 3.3.151 - Notifications from the bell icon |
| Figure 3.3.152 - Screen layout: System log (organization web) | Figure 3.3.152 - System log (organization web) |
| Figure 3.3.153 - Screen layout: System log (platform administration web) | Figure 3.3.153 - System log (platform administration web) |
| Figure 3.3.154 - Screen layout: Generate questions with AI | Figure 3.3.154 - Generate questions with AI |
| Figure 3.3.155 - Screen layout: AI overview, Question generation | Figure 3.3.155 - AI overview, Question generation |
| Figure 3.3.156 - Screen layout: AI prompts | Figure 3.3.156 - AI prompts |
| Figure 3.3.157 - Screen layout: Exam Templates (platform administration web) | Figure 3.3.157 - Exam Templates (platform administration web) |
| Figure 3.3.158 - Screen layout: Create exam template | Figure 3.3.158 - Create exam template |
| Figure 3.3.159 - Screen layout: Edit exam template draft | Figure 3.3.159 - Edit exam template draft |
| Figure 3.3.160 - Screen layout: Exam template detail | Figure 3.3.160 - Exam template detail |
| Figure 3.3.161 - Screen layout: Exam templates (organization web) | Figure 3.3.161 - Exam templates (organization web) |

### B. Class / Sequence diagram: đưa loại sơ đồ ra sau, trong ngoặc — 85 chú thích

| Hiện tại | Đề xuất |
|---|---|
| Figure 4.3.1.1.1 - Class diagram: Sign in and refresh the token | Figure 4.3.1.1.1 - Sign in and refresh the token (class diagram) |
| Figure 4.3.1.1.2a - Sequence diagram: Sign in and refresh the token - Enter username and password | Figure 4.3.1.1.2a - Sign in and refresh the token: enter username and password (sequence diagram) |
| Figure 4.3.1.1.2b - Sequence diagram: Sign in and refresh the token - Refresh the token | Figure 4.3.1.1.2b - Sign in and refresh the token: refresh the token (sequence diagram) |
| Figure 4.3.1.2.1 - Class diagram: Reset a forgotten password | Figure 4.3.1.2.1 - Reset a forgotten password (class diagram) |
| Figure 4.3.1.2.2a - Sequence diagram: Reset a forgotten password - Enter e-mail and request a reset link | Figure 4.3.1.2.2a - Reset a forgotten password: enter e-mail and request a reset link (sequence diagram) |
| Figure 4.3.1.2.2b - Sequence diagram: Reset a forgotten password - Open the link and enter a new password | Figure 4.3.1.2.2b - Reset a forgotten password: open the link and enter a new password (sequence diagram) |
| Figure 4.3.2.1.1 - Class diagram: Submit an organization application | Figure 4.3.2.1.1 - Submit an organization application (class diagram) |
| Figure 4.3.2.1.2 - Sequence diagram: Submit an organization application | Figure 4.3.2.1.2 - Submit an organization application (sequence diagram) |
| Figure 4.3.3.1.1 - Class diagram: Approve an application and create the first Host | Figure 4.3.3.1.1 - Approve an application and create the first Host (class diagram) |
| Figure 4.3.3.1.2 - Sequence diagram: Approve an application and create the first Host | Figure 4.3.3.1.2 - Approve an application and create the first Host (sequence diagram) |
| Figure 4.3.4.1.1 - Class diagram: System Configuration | Figure 4.3.4.1.1 - System Configuration (class diagram) |
| Figure 4.3.4.1.2 - Sequence diagram: System Configuration | Figure 4.3.4.1.2 - System Configuration (sequence diagram) |
| Figure 4.3.5.1.1 - Class diagram: Service Plan Management | Figure 4.3.5.1.1 - Service Plan Management (class diagram) |
| Figure 4.3.5.1.2 - Sequence diagram: Service Plan Management | Figure 4.3.5.1.2 - Service Plan Management (sequence diagram) |
| Figure 4.3.6.1.1 - Class diagram: Organization (Tenant) Account Management | Figure 4.3.6.1.1 - Organization (Tenant) Account Management (class diagram) |
| Figure 4.3.6.1.2 - Sequence diagram: Organization (Tenant) Account Management | Figure 4.3.6.1.2 - Organization (Tenant) Account Management (sequence diagram) |
| Figure 4.3.7.1.1 - Class diagram: Author a question and send it for approval | Figure 4.3.7.1.1 - Author a question and send it for approval (class diagram) |
| Figure 4.3.7.1.2a - Sequence diagram: Author a question and send it for approval - Fill in the question form and save | Figure 4.3.7.1.2a - Author a question and send it for approval: fill in the question form and save (sequence diagram) |
| Figure 4.3.7.1.2b - Sequence diagram: Author a question and send it for approval - Send the question for approval | Figure 4.3.7.1.2b - Author a question and send it for approval: send the question for approval (sequence diagram) |
| Figure 4.3.7.2.1 - Class diagram: Approve a question | Figure 4.3.7.2.1 - Approve a question (class diagram) |
| Figure 4.3.7.2.2 - Sequence diagram: Approve a question | Figure 4.3.7.2.2 - Approve a question (sequence diagram) |
| Figure 4.3.7.3.1 - Class diagram: Upload an image or audio file to Cloudinary | Figure 4.3.7.3.1 - Upload an image or audio file to Cloudinary (class diagram) |
| Figure 4.3.7.3.2a - Sequence diagram: Upload an image or audio file to Cloudinary - Request the upload | Figure 4.3.7.3.2a - Upload an image or audio file to Cloudinary: request the upload (sequence diagram) |
| Figure 4.3.7.3.2b - Sequence diagram: Upload an image or audio file to Cloudinary - Complete the upload | Figure 4.3.7.3.2b - Upload an image or audio file to Cloudinary: complete the upload (sequence diagram) |
| Figure 4.3.8.1.1 - Class diagram: Grading Rubric | Figure 4.3.8.1.1 - Grading Rubric (class diagram) |
| Figure 4.3.8.1.2a - Sequence diagram: Grading Rubric - Create and Submit a Rubric | Figure 4.3.8.1.2a - Grading Rubric: create and Submit a Rubric (sequence diagram) |
| Figure 4.3.8.1.2b - Sequence diagram: Grading Rubric - Review and Activate a Rubric Version | Figure 4.3.8.1.2b - Grading Rubric: review and Activate a Rubric Version (sequence diagram) |
| Figure 4.3.9.1.1 - Class diagram: Create an order and a PayOS payment link | Figure 4.3.9.1.1 - Create an order and a PayOS payment link (class diagram) |
| Figure 4.3.9.1.2 - Sequence diagram: Create an order and a PayOS payment link | Figure 4.3.9.1.2 - Create an order and a PayOS payment link (sequence diagram) |
| Figure 4.3.9.2.1 - Class diagram: PayOS webhook activates the purchased plan | Figure 4.3.9.2.1 - PayOS webhook activates the purchased plan (class diagram) |
| Figure 4.3.9.2.2 - Sequence diagram: PayOS webhook activates the purchased plan | Figure 4.3.9.2.2 - PayOS webhook activates the purchased plan (sequence diagram) |
| Figure 4.3.9.3.1 - Class diagram: Platform grants a license to an organization | Figure 4.3.9.3.1 - Platform grants a license to an organization (class diagram) |
| Figure 4.3.9.3.2 - Sequence diagram: Platform grants a license to an organization | Figure 4.3.9.3.2 - Platform grants a license to an organization (sequence diagram) |
| Figure 4.3.10.1.1 - Class diagram: Import Students from an .xlsx roster | Figure 4.3.10.1.1 - Import Students from an .xlsx roster (class diagram) |
| Figure 4.3.10.1.2 - Sequence diagram: Import Students from an .xlsx roster | Figure 4.3.10.1.2 - Import Students from an .xlsx roster (sequence diagram) |
| Figure 4.3.11.1.1 - Class diagram: Add a Student to a class | Figure 4.3.11.1.1 - Add a Student to a class (class diagram) |
| Figure 4.3.11.1.2 - Sequence diagram: Add a Student to a class | Figure 4.3.11.1.2 - Add a Student to a class (sequence diagram) |
| Figure 4.3.12.1.1 - Class diagram: Create an Exam | Figure 4.3.12.1.1 - Create an Exam (class diagram) |
| Figure 4.3.12.1.2 - Sequence diagram: Create an Exam | Figure 4.3.12.1.2 - Create an Exam (sequence diagram) |
| Figure 4.3.13.1.1 - Class diagram: Take the Exam | Figure 4.3.13.1.1 - Take the Exam (class diagram) |
| Figure 4.3.13.1.2 - Sequence diagram: Take the Exam | Figure 4.3.13.1.2 - Take the Exam (sequence diagram) |
| Figure 4.3.13.2.1 - Class diagram: Objective Scoring | Figure 4.3.13.2.1 - Objective Scoring (class diagram) |
| Figure 4.3.13.2.2 - Sequence diagram: Objective Scoring | Figure 4.3.13.2.2 - Objective Scoring (sequence diagram) |
| Figure 4.3.14.1.1 - Class diagram: Take Student Attendance | Figure 4.3.14.1.1 - Take Student Attendance (class diagram) |
| Figure 4.3.14.1.2 - Sequence diagram: Take Student Attendance | Figure 4.3.14.1.2 - Take Student Attendance (sequence diagram) |
| Figure 4.3.14.2.1 - Class diagram: Report Incidents | Figure 4.3.14.2.1 - Report Incidents (class diagram) |
| Figure 4.3.14.2.2 - Sequence diagram: Report Incidents | Figure 4.3.14.2.2 - Report Incidents (sequence diagram) |
| Figure 4.3.14.3.1 - Class diagram: Handle Incidents | Figure 4.3.14.3.1 - Handle Incidents (class diagram) |
| Figure 4.3.14.3.2 - Sequence diagram: Handle Incidents | Figure 4.3.14.3.2 - Handle Incidents (sequence diagram) |
| Figure 4.3.15.1.1 - Class diagram: Examiner Marking | Figure 4.3.15.1.1 - Examiner Marking (class diagram) |
| Figure 4.3.15.1.2 - Sequence diagram: Examiner Marking | Figure 4.3.15.1.2 - Examiner Marking (sequence diagram) |
| Figure 4.3.16.1.1 - Class diagram: AI Scoring | Figure 4.3.16.1.1 - AI Scoring (class diagram) |
| Figure 4.3.16.1.2 - Sequence diagram: AI Scoring | Figure 4.3.16.1.2 - AI Scoring (sequence diagram) |
| Figure 4.3.17.1.1 - Class diagram: Publish Results | Figure 4.3.17.1.1 - Publish Results (class diagram) |
| Figure 4.3.17.1.2 - Sequence diagram: Publish Results | Figure 4.3.17.1.2 - Publish Results (sequence diagram) |
| Figure 4.3.18.1.1 - Class diagram: Dashboards | Figure 4.3.18.1.1 - Dashboards (class diagram) |
| Figure 4.3.18.1.2a - Sequence diagram: Dashboards - Host Dashboard | Figure 4.3.18.1.2a - Dashboards: host Dashboard (sequence diagram) |
| Figure 4.3.18.1.2b - Sequence diagram: Dashboards - Admin Dashboards | Figure 4.3.18.1.2b - Dashboards: admin Dashboards (sequence diagram) |
| Figure 4.3.19.1.1 - Class diagram: Start a practice session and answer an item | Figure 4.3.19.1.1 - Start a practice session and answer an item (class diagram) |
| Figure 4.3.19.1.2a - Sequence diagram: Start a practice session and answer an item - Start a practice session | Figure 4.3.19.1.2a - Start a practice session and answer an item: start a practice session (sequence diagram) |
| Figure 4.3.19.1.2b - Sequence diagram: Start a practice session and answer an item - Begin the session | Figure 4.3.19.1.2b - Start a practice session and answer an item: begin the session (sequence diagram) |
| Figure 4.3.19.1.2c - Sequence diagram: Start a practice session and answer an item - Answer a question | Figure 4.3.19.1.2c - Start a practice session and answer an item: answer a question (sequence diagram) |
| Figure 4.3.19.2.1 - Class diagram: Practice AI scoring worker | Figure 4.3.19.2.1 - Practice AI scoring worker (class diagram) |
| Figure 4.3.19.2.2 - Sequence diagram: Practice AI scoring worker | Figure 4.3.19.2.2 - Practice AI scoring worker (sequence diagram) |
| Figure 4.3.19.3.1 - Class diagram: Start a practice mock test | Figure 4.3.19.3.1 - Start a practice mock test (class diagram) |
| Figure 4.3.19.3.2 - Sequence diagram: Start a practice mock test | Figure 4.3.19.3.2 - Start a practice mock test (sequence diagram) |
| Figure 4.3.20.1.1 - Class diagram: Send a study-chat message | Figure 4.3.20.1.1 - Send a study-chat message (class diagram) |
| Figure 4.3.20.1.2 - Sequence diagram: Send a study-chat message | Figure 4.3.20.1.2 - Send a study-chat message (sequence diagram) |
| Figure 4.3.21.1.1 - Class diagram: Host raises a support ticket and the platform team replies | Figure 4.3.21.1.1 - Host raises a support ticket and the platform team replies (class diagram) |
| Figure 4.3.21.1.2a - Sequence diagram: Host raises a support ticket and the platform team replies - Fill in the support ticket | Figure 4.3.21.1.2a - Host raises a support ticket and the platform team replies: fill in the support ticket (sequence diagram) |
| Figure 4.3.21.1.2b - Sequence diagram: Host raises a support ticket and the platform team replies - Change the ticket status | Figure 4.3.21.1.2b - Host raises a support ticket and the platform team replies: change the ticket status (sequence diagram) |
| Figure 4.3.21.1.2c - Sequence diagram: Host raises a support ticket and the platform team replies - Reply with a note | Figure 4.3.21.1.2c - Host raises a support ticket and the platform team replies: reply with a note (sequence diagram) |
| Figure 4.3.22.1.1 - Class diagram: Audit Log | Figure 4.3.22.1.1 - Audit Log (class diagram) |
| Figure 4.3.22.1.2a - Sequence diagram: Audit Log - Record an Action and View the Organization Audit Log | Figure 4.3.22.1.2a - Audit Log: record an Action and View the Organization Audit Log (sequence diagram) |
| Figure 4.3.22.1.2b - Sequence diagram: Audit Log - View the Platform Audit Log | Figure 4.3.22.1.2b - Audit Log: view the Platform Audit Log (sequence diagram) |
| Figure 4.3.23.1.1 - Class diagram: AI Question Generation | Figure 4.3.23.1.1 - AI Question Generation (class diagram) |
| Figure 4.3.23.1.2a - Sequence diagram: AI Question Generation - Submit an AI Question Generation Job | Figure 4.3.23.1.2a - AI Question Generation: submit an AI Question Generation Job (sequence diagram) |
| Figure 4.3.23.1.2b - Sequence diagram: AI Question Generation - Generate, Review and Save Each Question | Figure 4.3.23.1.2b - AI Question Generation: generate, Review and Save Each Question (sequence diagram) |
| Figure 4.3.24.1.1 - Class diagram: Submit, approve and activate an exam definition | Figure 4.3.24.1.1 - Submit, approve and activate an exam definition (class diagram) |
| Figure 4.3.24.1.2a - Sequence diagram: Submit, approve and activate an exam definition - Send the exam definition for approval | Figure 4.3.24.1.2a - Submit, approve and activate an exam definition: send the exam definition for approval (sequence diagram) |
| Figure 4.3.24.1.2b - Sequence diagram: Submit, approve and activate an exam definition - Activate the exam definition | Figure 4.3.24.1.2b - Submit, approve and activate an exam definition: activate the exam definition (sequence diagram) |
| Figure 4.3.24.2.1 - Class diagram: Host creates, checks and activates an exam template | Figure 4.3.24.2.1 - Host creates, checks and activates an exam template (class diagram) |
| Figure 4.3.24.2.2a - Sequence diagram: Host creates, checks and activates an exam template - Create a template from the platform default | Figure 4.3.24.2.2a - Host creates, checks and activates an exam template: create a template from the platform default (sequence diagram) |
| Figure 4.3.24.2.2b - Sequence diagram: Host creates, checks and activates an exam template - Check the template | Figure 4.3.24.2.2b - Host creates, checks and activates an exam template: check the template (sequence diagram) |
| Figure 4.3.24.2.2c - Sequence diagram: Host creates, checks and activates an exam template - Activate the template | Figure 4.3.24.2.2c - Host creates, checks and activates an exam template: activate the template (sequence diagram) |

### C. Bảng Class Specifications — 35 chú thích

| Hiện tại | Đề xuất |
|---|---|
| Table 3.1.1: Class Specifications – Sign in and refresh the token | Table 3.1.1 - Sign in and refresh the token (class specifications) |
| Table 3.1.2: Class Specifications – Reset a forgotten password | Table 3.1.2 - Reset a forgotten password (class specifications) |
| Table 3.2.1: Class Specifications – Submit an organization application | Table 3.2.1 - Submit an organization application (class specifications) |
| Table 3.3.1: Class Specifications – Approve an application and create the first Host | Table 3.3.1 - Approve an application and create the first Host (class specifications) |
| Table 3.4.1: Class Specifications – System Configuration | Table 3.4.1 - System Configuration (class specifications) |
| Table 3.5.1: Class Specifications – Service Plan Management | Table 3.5.1 - Service Plan Management (class specifications) |
| Table 3.6.1: Class Specifications – Organization (Tenant) Account Management | Table 3.6.1 - Organization (Tenant) Account Management (class specifications) |
| Table 3.7.1: Class Specifications – Author a question and send it for approval | Table 3.7.1 - Author a question and send it for approval (class specifications) |
| Table 3.7.2: Class Specifications – Approve a question | Table 3.7.2 - Approve a question (class specifications) |
| Table 3.7.3: Class Specifications – Upload an image or audio file to Cloudinary | Table 3.7.3 - Upload an image or audio file to Cloudinary (class specifications) |
| Table 3.8.1: Class Specifications – Grading Rubric | Table 3.8.1 - Grading Rubric (class specifications) |
| Table 3.9.1: Class Specifications – Create an order and a PayOS payment link | Table 3.9.1 - Create an order and a PayOS payment link (class specifications) |
| Table 3.9.2: Class Specifications – PayOS webhook activates the purchased plan | Table 3.9.2 - PayOS webhook activates the purchased plan (class specifications) |
| Table 3.9.3: Class Specifications – Platform grants a license to an organization | Table 3.9.3 - Platform grants a license to an organization (class specifications) |
| Table 3.10.1: Class Specifications – Import Students from an .xlsx roster | Table 3.10.1 - Import Students from an .xlsx roster (class specifications) |
| Table 3.11.1: Class Specifications – Add a Student to a class | Table 3.11.1 - Add a Student to a class (class specifications) |
| Table 3.12.1: Class Specifications – Create an Exam | Table 3.12.1 - Create an Exam (class specifications) |
| Table 3.13.1: Class Specifications – Take the Exam | Table 3.13.1 - Take the Exam (class specifications) |
| Table 3.13.2: Class Specifications – Objective Scoring | Table 3.13.2 - Objective Scoring (class specifications) |
| Table 3.14.1: Class Specifications – Take Student Attendance | Table 3.14.1 - Take Student Attendance (class specifications) |
| Table 3.14.2: Class Specifications – Report Incidents | Table 3.14.2 - Report Incidents (class specifications) |
| Table 3.14.3: Class Specifications – Handle Incidents | Table 3.14.3 - Handle Incidents (class specifications) |
| Table 3.15.1: Class Specifications – Examiner Marking | Table 3.15.1 - Examiner Marking (class specifications) |
| Table 3.16.1: Class Specifications – AI Scoring | Table 3.16.1 - AI Scoring (class specifications) |
| Table 3.17.1: Class Specifications – Publish Results | Table 3.17.1 - Publish Results (class specifications) |
| Table 3.18.1: Class Specifications – Dashboards | Table 3.18.1 - Dashboards (class specifications) |
| Table 3.19.1: Class Specifications – Start a practice session and answer an item | Table 3.19.1 - Start a practice session and answer an item (class specifications) |
| Table 3.19.2: Class Specifications – Practice AI scoring worker | Table 3.19.2 - Practice AI scoring worker (class specifications) |
| Table 3.19.3: Class Specifications – Start a practice mock test | Table 3.19.3 - Start a practice mock test (class specifications) |
| Table 3.20.1: Class Specifications – Send a study-chat message | Table 3.20.1 - Send a study-chat message (class specifications) |
| Table 3.21.1: Class Specifications – Host raises a support ticket and the platform team replies | Table 3.21.1 - Host raises a support ticket and the platform team replies (class specifications) |
| Table 3.22.1: Class Specifications – Audit Log | Table 3.22.1 - Audit Log (class specifications) |
| Table 3.23.1: Class Specifications – AI Question Generation | Table 3.23.1 - AI Question Generation (class specifications) |
| Table 3.24.1: Class Specifications – Submit, approve and activate an exam definition | Table 3.24.1 - Submit, approve and activate an exam definition (class specifications) |
| Table 3.24.2: Class Specifications – Host creates, checks and activates an exam template | Table 3.24.2 - Host creates, checks and activates an exam template (class specifications) |

### D. Use case diagram — 5 chú thích

| Hiện tại | Đề xuất |
|---|---|
| Figure 3.2.2 - Use case diagram 1: Platform operations | Figure 3.2.2 - Platform operations use case diagram |
| Figure 3.2.3 - Use case diagram 2: Academic content | Figure 3.2.3 - Academic content use case diagram |
| Figure 3.2.4 - Use case diagram 3: Organization management | Figure 3.2.4 - Organization management use case diagram |
| Figure 3.2.5 - Use case diagram 4: Exam operations | Figure 3.2.5 - Exam operations use case diagram |
| Figure 3.2.6 - Use case diagram 5: Student practice and account | Figure 3.2.6 - Student practice and account use case diagram |

### E. Rút gọn chú thích quá dài — 28 chú thích

| Hiện tại | Đề xuất |
|---|---|
| Figure 1.1. PTEPrep feature mind map: seven product areas and external services around the platform. | Figure 1.1 - PTEPrep feature mind map |
| Figure 3.1.1 - System context diagram of PTE Prep | Figure 3.1.1 - System context diagram |
| Figure 3.1.2 - Core lifecycles and workflows of PTE Prep (UML activity diagram) | Figure 3.1.2 - Core workflows activity diagram |
| Figure 3.1.3 - End-to-end lifecycle of an exam attempt (state machine) | Figure 3.1.3 - Exam attempt state machine diagram |
| Figure 3.2.1 - Use Case Overview Diagram | Figure 3.2.1 - Use case overview diagram |
| Figure 3.3.4 - Conceptual entity relationship diagram of PTE Prep | Figure 3.3.4 - Conceptual ERD |
| Figure 4.2.1 - Conceptual ERD of PTE Prep | Figure 4.2.1 - Conceptual ERD |
| Figure 4.2.2 - Logical ERD of PTE Prep | Figure 4.2.2 - Logical ERD |
| Figure 4.2.3 - Physical database schema of PTE Prep | Figure 4.2.3 - Physical database schema |
| Figure 6.2.2.5 - Mailpit inbox that receives all e-mail of the local stack | Figure 6.2.2.5 - Mailpit inbox |
| Figure 6.2.2.6 - Organization Portal at http://localhost:3000 | Figure 6.2.2.6 - Organization Portal |
| Figure 6.2.2.7 - Admin System at http://localhost:3001 | Figure 6.2.2.7 - Admin System |
| Figure 6.1 - Main flows of the platform (registration and onboarding, exam preparation and delivery, scoring and publication, practice) | Figure 6.1 - Main flows of the platform |
| Figure 6.3 - Applications list of the Admin System with the View details action of a pending application | Figure 6.3 - Applications list of the Admin System |
| Figure 6.8 - Grant package wizard of License Code (steps: Organization, Details, Confirm) | Figure 6.8 - Grant package wizard |
| Figure 6.10 - Learners list with search, filters, Import students and Add student | Figure 6.10 - Learners list |
| Figure 6.12 - Import students dialog (download the template, upload the .xlsx file, Review file) | Figure 6.12 - Import students dialog |
| Figure 6.14 - Exam templates: the default template and the templates of the organization | Figure 6.14 - Exam templates |
| Figure 6.15 - New template dialog (a copy of the default template) | Figure 6.15 - New template dialog |
| Figure 6.16 - Template detail with the task types and the questions available | Figure 6.16 - Template detail |
| Figure 6.22 - Proctor overview: the sessions assigned to the Proctor | Figure 6.22 - Proctor overview |
| Figure 6.23 - Session page of the Proctor: attendance summary and Student roster | Figure 6.23 - Session page of the Proctor |
| Figure 6.24 - Incidents tab: reporting and following incidents | Figure 6.24 - Incidents tab |
| Figure 6.25 - Task screen of the exam client (Read Aloud), shown full screen with the item number and the remaining time at the top | Figure 6.25 - Task screen of the exam client (Read Aloud) |
| Figure 6.29 - Score summary and answers of one attempt (Host, Submissions tab) | Figure 6.29 - Score summary of one attempt (Host) |
| Figure 6.32 - A practice session: a Read Aloud question | Figure 6.32 - Practice session (Read Aloud) |
| Figure 6.36 - AI assistant panel with the suggested questions and the daily counter | Figure 6.36 - AI assistant panel |
| Figure 6.38 - My plan with the package, expiry and Student capacity | Figure 6.38 - My plan |

### F. Chỉ thống nhất dấu phân cách " - " — 12 chú thích

| Hiện tại | Đề xuất |
|---|---|
| Figure 2.1. Work breakdown by software package (man-days). | Figure 2.1 - Work breakdown by software package (man-days) |
| Figure 2.2. Software development process model. | Figure 2.2 - Software development process model |
| Figure 2.3. Quality management flow. | Figure 2.3 - Quality management flow |
| Figure 2.4. Master schedule overview. | Figure 2.4 - Master schedule overview |
| Figure 2.5. Source control and deployment flow. | Figure 2.5 - Source control and deployment flow |
| Table 1.1: Component Descriptions | Table 1.1 - Component Descriptions |
| Table 1.2.1: Backend Package Descriptions | Table 1.2.1 - Backend Package Descriptions |
| Table 1.2.2: Web Package Descriptions | Table 1.2.2 - Web Package Descriptions |
| Table 1.2.3: Practice Web Package Descriptions | Table 1.2.3 - Practice Web Package Descriptions |
| Table 1.2.4: Exam Client Package Descriptions | Table 1.2.4 - Exam Client Package Descriptions |
| Table 2.3: Table Descriptions | Table 2.3 - Table Descriptions |
| Table 3: Features of the detailed design | Table 3 - Features of the detailed design |
