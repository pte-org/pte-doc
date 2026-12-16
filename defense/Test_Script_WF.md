# Kịch bản test lại 4 workflow (theo BM04 – Commitment)

Chạy theo thứ tự **WF-01 → WF-02 → WF-03 → WF-04**: workflow sau dùng dữ liệu của workflow trước. Bắt đầu từ dữ liệu sạch (chỉ có tài khoản Platform Admin).

- Admin web (vendor): https://pte-vendor.duckdns.org
- Organization web (tenant): https://pte-tenant.duckdns.org
- Practice web: https://pte-practice.duckdns.org
- Exam client: bản Windows mới nhất (đã có bản sửa D-01, D-02)

Ghi kết quả: ✅ đạt · ❌ lỗi (ghi chú lại màn hình + thông báo) · ⏭ bỏ qua.

---

## 0. Chuẩn bị (5 phút)

| # | Việc | Kết quả |
|---|---|---|
| 0.1 | Platform Admin đăng nhập admin web | |
| 0.2 | Platform users → tạo 1 **Academic Staff (A)** và 2 **Academic Manager (M1, M2)**, đăng nhập lần đầu và đổi mật khẩu | |
| 0.3 | AI settings: kiểm tra AI provider đang bật (cần cho AI tạo câu hỏi, chấm Speaking/Writing) | |
| 0.4 | Chuẩn bị file Excel 20 học viên (họ tên + email, đúng mẫu tải từ màn Import) và file 40 học viên | |
| 0.5 | Có 1 máy Windows có micro, loa, mạng để chạy exam client | |

---

## WF-01 – Prepare platform resources (Quang)

### DS-01a – Luồng chính
| # | Bước | Mong đợi | KQ |
|---|---|---|---|
| 1 | A mở **Create question** → AI creation: Describe Image, kênh Exam, CEFR B2, chủ đề "renewable energy" | Màn hình live hiện AI writer viết, AI reviewer kiểm tra, vẽ biểu đồ, kiểm tra ảnh | |
| 2 | Kết quả đổ về form, A sửa 1 câu trong reference answer → **Save** | Câu hỏi ở trạng thái **Draft**; trước bước này chưa có gì được lưu | |
| 3 | A **Submit** → M1 **Approve** | Câu hỏi **Approved**, có ảnh biểu đồ, tác giả là A | |
| 4 | M1 kích hoạt **platform exam template** | Template **Active** | |
| 5 | A tạo **Write Essay rubric v2**, thử trên bài mẫu trong **scoring simulator**, Submit → M1 Approve + Activate | v2 **Active**, v1 **Retired** | |
| 6 | Platform Admin tạo plan "Standard – 50 Students" → **Activate** | Plan **Active**, đang bán | |
| 7 | Mở **Audit log** | Có đủ các lần duyệt ở trên | |

### Exception
| ID | Bước | Mong đợi | KQ |
|---|---|---|---|
| DS-01b | A tạo câu **Repeat Sentence** không có audio → Submit | Bị chặn, báo thiếu audio, vẫn **Draft** | |
| DS-01c | M1 tự viết 1 câu hỏi + 1 rubric rồi tự Approve; sau đó M2 Approve | M1 bị từ chối (không tự duyệt), M2 duyệt được | |
| DS-01d | Template cần nhiều câu Describe Image hơn số đã duyệt → M1 Activate | Bị chặn, báo đúng task type + số cần/số có | |
| DS-01e | Tắt AI provider (AI settings) → A chạy AI creation → sau đó tự viết tay và Save | AI báo không hoàn thành, không lưu gì; câu viết tay lưu **Draft**. Nhớ bật lại provider | |

---

## WF-02 – Onboard an organization (Ninh)

### DS-02a – Luồng chính
| # | Bước | Mong đợi | KQ |
|---|---|---|---|
| 1 | Mở trang đăng ký tổ chức (tenant web) → gửi form "Demo Academy" | Gửi thành công, chờ duyệt | |
| 2 | Platform Admin → Applications → **Approve** | Tổ chức **Active**, đúng **1** Host account, email đăng nhập được gửi | |
| 3 | Host đăng nhập bằng tài khoản trong email, đổi mật khẩu | Vào được dashboard Host | |
| 4 | Host mua plan Standard bằng **PayOS** | Order **Paid**, có subscription **Active** (⚠ production là PayOS thật – nếu không muốn trả tiền thật thì ⏭ và dùng bước 5) | |
| 5 | Platform Admin → **Grant package** plan thứ 2 cho Demo Academy | Có thêm subscription Active, ghi nhận như 1 license code; Host không phải nhập code | |
| 6 | Host **Import students** file 20 người → xem preview → Confirm | 20 tài khoản được tạo | |
| 7 | Host tải **file mật khẩu** | Username = mã tổ chức + phần ngẫu nhiên | |
| 8 | Host tạo program + class "PTE-A1", thêm 20 học viên | Cả 20 người ở trong lớp | |
| 9 | Host tạo 1 **Proctor** và 1 **Examiner** (Exam staff) | Email mật khẩu tạm; đăng nhập lần đầu bắt đổi mật khẩu | |
| 10 | 1 học viên đăng nhập practice web bằng username được cấp | Đăng nhập được | |
| 11 | Audit log | Có approve, payment/grant, import | |

### Exception
| ID | Bước | Mong đợi | KQ |
|---|---|---|---|
| DS-02b | Gửi form đăng ký mới trùng **mã số thuế** Demo Academy | Bị từ chối, báo trùng mã số thuế | |
| DS-02c | Import file **40** học viên (giới hạn 50, đã có 20) | Bị từ chối, báo vượt giới hạn; **không** tạo tài khoản nào | |
| DS-02d | Suspend 1 tổ chức khác → Platform Admin Grant package cho tổ chức đó | Bị từ chối, báo tổ chức không active | |
| DS-02e | Host mở trang thanh toán của 1 order mới rồi quay lại không trả | Order vẫn **Pending**, không tạo subscription, sau đó hết hạn (⏭ nếu không dùng PayOS) | |

---

## WF-03 – Run an exam (Phát)

### DS-03a – Luồng chính
| # | Bước | Mong đợi | KQ |
|---|---|---|---|
| 1 | Host **Create exam**: chọn template, thêm lớp PTE-A1, gán Proctor (đặt giờ bắt đầu gần, vd +10 phút) | Wizard đi hết các bước | |
| 2 | Chạy **check** → **Generate** → preview read-only trong exam client → **Publish** | Exam **Scheduled**, có version cố định, học viên **Enrolled** | |
| 3 | Đến giờ: exam tự mở | Trạng thái **Open** | |
| 4 | Học viên mở exam client → **device check** (mic, loa, mạng, màn hình) → bắt đầu | Không qua device check thì không vào được | |
| 5 | Proctor mở Live monitoring → điểm danh, **report 1 incident** | Attendance + incident được lưu | |
| 6 | Học viên làm đủ Reading, Listening (có **Highlight Incorrect Words**: click 1 lần chọn từ), Speaking, Writing | Click chọn từ được (D-02 đã sửa) | |
| 7 | Học viên **Finish / Submit** | Nộp được, **không** kẹt "still uploading" (D-01 đã sửa) | |
| 8 | Exam đóng đúng giờ kết thúc | **Closed**; câu khách quan đã có điểm | |
| 9 | Host bắt đầu chấm, gán Examiner | Speaking/Writing có điểm AI, ghi rubric version | |
| 10 | Examiner **accept** 1 điểm AI và **sửa** 1 điểm khác → Submit | Điểm Examiner là điểm chính thức | |
| 11 | Host xem điểm cuối → **Publish** | Mỗi học viên nhận **email** chỉ có điểm của mình | |

### Exception
| ID | Bước | Mong đợi | KQ |
|---|---|---|---|
| DS-03b | Khi đang thi: tắt mạng ~60s, vẫn làm tiếp, bấm **Alt+Tab** 1 lần, bấm Submit khi còn offline → bật mạng → **Retry submit** | Không mất câu nào; Alt+Tab ghi 1 incident; offline không submit được; có mạng lại thì gửi đủ, không trùng | |
| DS-03c | Tắt AI provider → Host bắt đầu chấm → bật lại → chấm lại câu lỗi | Câu Speaking/Writing hiện **Scoring failed**; chấm lại ra đúng 1 điểm, không trùng | |
| DS-03d | Còn 1 câu Examiner chưa chấm → Host Publish → Examiner chấm → Publish lại | Lần 1 bị chặn và nêu câu thiếu điểm; lần 2 thành công, học viên nhận email | |

---

## WF-04 – Complete a practice session (Hùng)

### DS-04a – Luồng chính
| # | Bước | Mong đợi | KQ |
|---|---|---|---|
| 1 | Học viên (Demo Academy, plan có practice) đăng nhập practice web | Vào được | |
| 2 | Chọn **Listening** practice theo skill | Tạo practice session | |
| 3 | Làm 1 câu multiple choice | Có kết quả ngay | |
| 4 | Làm 1 câu **Summarize Spoken Text** | Hiện **Pending**, sau đó có điểm | |
| 5 | Thoát session, vào lại | Tiếp tục đúng chỗ đã dừng | |
| 6 | Hoàn thành session | **Completed** | |
| 7 | Mở trang **Progress** | Chỉ tính phần đã hoàn thành | |

### Exception
| ID | Bước | Mong đợi | KQ |
|---|---|---|---|
| DS-04b | Suspend tổ chức → học viên thử bắt đầu practice | Bị khóa, hiện lý do, không tạo session (nhớ **Reactivate** lại) | |
| DS-04c | Tắt AI provider → học viên ghi âm **Read Aloud** và submit → bật lại → **Retry** | Hiện **Failed** + nút Retry, giữ bản ghi âm; Retry ra điểm | |

---

## Tổng kết

| Workflow | Main | Exception đạt | Ghi chú lỗi |
|---|---|---|---|
| WF-01 | /1 | /4 | |
| WF-02 | /1 | /4 | |
| WF-03 | /1 | /3 | |
| WF-04 | /1 | /2 | |

Cam kết Defense 1.1 (BM04): 4/4 main chạy hết, ít nhất 11/13 exception đạt, không còn lỗi High.
