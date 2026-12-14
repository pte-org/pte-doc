# Rà soát thông báo dạng alert trên frontend

Ngày rà soát: 2026-12-14. Phạm vi: `pte-web/apps/tenant-web`, `pte-web/apps/vendor-web`, `pte-web/packages`, `pte-practice` (bỏ qua test, story và chính component `Alert`).

## Cách đếm

- `pte-web`: mọi chỗ render `<Alert>` của `@pte/ui`, cộng các thẻ tự viết có `role="alert"`.
- `pte-practice`: không dùng `Alert`; đếm `<ErrorBanner>` và các thẻ có `role="alert"`.
- Mỗi chỗ được phân loại bằng tay theo điều kiện hiển thị: kết quả của `useMutation` / thao tác người dùng, lỗi của `useQuery`, validation, hay trạng thái cố định.
- Toast hiện có: tenant-web 74 lời gọi `showToast` (42 file), vendor-web 120 (45 file); pte-practice có hệ toast riêng (`common/components/Toast.tsx`).

## Tổng hợp

| Ứng dụng | A1 | A2 | B | C | D | E | Tổng |
|---|---:|---:|---:|---:|---:|---:|---:|
| tenant-web | 17 | 25 | 31 | 10 | 55 | 11 | 149 |
| vendor-web | 19 | 24 | 39 | 6 | 38 | 0 | 126 |
| pte-practice | 0 | 8 | 6 | 4 | 0 | 10 | 28 |
| packages/ui | 0 | 0 | 1 | 0 | 0 | 0 | 1 |
| **Tổng** | 36 | 57 | 77 | 20 | 93 | 21 | **304** |

- **A1 — Kết quả thao tác hiển thị trên trang (nên chuyển sang toast)**
- **A2 — Lỗi/kết quả submit trong modal, dialog hoặc form (cân nhắc chuyển sang toast)**
- **B — Lỗi tải dữ liệu / không tìm thấy (giữ, là trạng thái của trang)**
- **C — Lỗi nhập liệu / validation (giữ cạnh ô nhập)**
- **D — Trạng thái, hướng dẫn, cảnh báo nghiệp vụ (giữ)**
- **E — Lỗi media, thiết bị, kết quả chấm của một câu (giữ)**

Đã chuyển trước đợt rà soát này (2026-12-14): thông báo của nút "Chấm lại", "Bắt đầu chấm AI" và lỗi phát hành báo cáo ở tab Bài nộp; các chỗ đó không còn trong bảng.

## Nhận xét

- **A1 (36 chỗ)** là nhóm nên chuyển sang toast chung: thông báo lỗi hoặc thành công của một nút bấm nhưng được gắn cố định lên trang, không tự tắt, và nhiều chỗ chồng nhau (ví dụ `ScoreTemplateListView` có 6 alert lỗi thao tác liền nhau).
- **A2 (57 chỗ)** nằm trong modal/form. Giữ inline vẫn hợp lý vì modal còn mở và người dùng cần sửa rồi gửi lại; nếu muốn thống nhất thì chuyển lỗi máy chủ sang toast, giữ lỗi từng trường ở nhóm C.
- **B, C, D, E (211 chỗ)** mô tả trạng thái hiện tại; chuyển sang toast sẽ làm mất thông tin khi toast tự tắt.
- Nhiều thông báo lỗi thao tác ở vendor-web đã dùng toast (`showToast(..., { tone: "error" })`) song song với alert ở chỗ khác, nên cách hiển thị hiện chưa nhất quán giữa các màn hình.

## A1 — Kết quả thao tác hiển thị trên trang (nên chuyển sang toast) — 36 chỗ

| Ứng dụng | Vị trí | Tone | Nội dung / điều kiện |
|---|---|---|---|
| tenant-web | `pte-web/apps/tenant-web/features/classes/components/PendingClassAssignmentBanner.tsx:48` | error | errorMessage(assignError) |
| tenant-web | `pte-web/apps/tenant-web/features/classes/components/_ImportExcelTab.tsx:165` | error | errorMessage(bulkAssign.error) |
| tenant-web | `pte-web/apps/tenant-web/features/commercialization/components/PaymentStatusView.tsx:87` | error | T.ORDER_ERROR |
| tenant-web | `pte-web/apps/tenant-web/features/commercialization/components/QuotaView.tsx:38` | error | errorMessage |
| tenant-web | `pte-web/apps/tenant-web/features/examStaff/components/ExamStaffRowActions.tsx:26` | error | actions.error |
| tenant-web | `pte-web/apps/tenant-web/features/examStaff/detail/components/StaffAccountTab.tsx:24` | error | editor.error |
| tenant-web | `pte-web/apps/tenant-web/features/examStaff/detail/components/StaffDetailView.tsx:54` | error | actions.error |
| tenant-web | `pte-web/apps/tenant-web/features/examoperations/components/StudentRosterTable.tsx:66` | error | unenrollErrorMessage |
| tenant-web | `pte-web/apps/tenant-web/features/exams/components/ExamInformationPanel.tsx:149` | error | lifecycle.lifecycleError |
| tenant-web | `pte-web/apps/tenant-web/features/exams/components/ExaminerAssignmentSection.tsx:246` | error | commitError |
| tenant-web | `pte-web/apps/tenant-web/features/exams/components/ExamsListView.tsx:35` | error | createErrorMessage |
| tenant-web | `pte-web/apps/tenant-web/features/exams/components/ProctorAssignmentSection.tsx:83` | error | unassignError |
| tenant-web | `pte-web/apps/tenant-web/features/hostTemplates/components/HostTemplateEditorView.tsx:205` | error | submitError |
| tenant-web | `pte-web/apps/tenant-web/features/hostTemplates/components/HostTemplatesListView.tsx:166` | error | actionError |
| tenant-web | `pte-web/apps/tenant-web/features/programs/components/ProgramsListView.tsx:185` | error | createErrorMessage |
| tenant-web | `pte-web/apps/tenant-web/features/studentDetail/components/StudentDetailView.tsx:41` | error | actions.error |
| tenant-web | `pte-web/apps/tenant-web/features/studentSearch/components/StudentSearchView.tsx:388` | error | mutationError |
| vendor-web | `pte-web/apps/vendor-web/features/aiadmin/components/_PromptWorkspace.tsx:138` | info | notice |
| vendor-web | `pte-web/apps/vendor-web/features/commercialization/components/AdminApplicationDetailView.tsx:198` | error | errorMessage |
| vendor-web | `pte-web/apps/vendor-web/features/commercialization/components/LicenseCodesView.tsx:321` | error | errorMessage |
| vendor-web | `pte-web/apps/vendor-web/features/commercialization/components/LicenseCodesView.tsx:529` | error | lookupError |
| vendor-web | `pte-web/apps/vendor-web/features/commercialization/components/PlanCatalogView.tsx:363` | error | errorMessage |
| vendor-web | `pte-web/apps/vendor-web/features/commercialization/components/PlatformSettingsView.tsx:153` | error | updateError |
| vendor-web | `pte-web/apps/vendor-web/features/questionbank/components/QuestionEditorForm.tsx:343` | error | error |
| vendor-web | `pte-web/apps/vendor-web/features/questionbank/components/QuestionEditorForm.tsx:345` | error | E.CREATE_REVISION |
| vendor-web | `pte-web/apps/vendor-web/features/questionbank/components/QuestionEditorForm.tsx:346` | error | E.SAVE |
| vendor-web | `pte-web/apps/vendor-web/features/questionbank/components/_QuestionTable.tsx:208` | error | getUserFacingApiErrorMessage(latestMutation.error, T.STATUS_UPDATE_ERROR) |
| vendor-web | `pte-web/apps/vendor-web/features/questiontemplate/components/QuestionTemplateView.tsx:259` | error | errorMessage( deleteMutation.error ?? submitMutation.error ?? approveMutation.er |
| vendor-web | `pte-web/apps/vendor-web/features/scoretemplate/components/ScoreTemplateDetailView.tsx:107` | error | getScoreTemplateErrorMessage(cloneMutation.error, SCORE_TEMPLATE_TEXT.CLONE_ERRO |
| vendor-web | `pte-web/apps/vendor-web/features/scoretemplate/components/ScoreTemplateListView.tsx:229` | error | createError |
| vendor-web | `pte-web/apps/vendor-web/features/scoretemplate/components/ScoreTemplateListView.tsx:231` | error | getScoreTemplateErrorMessage(createMutation.error, T.CREATE_ERROR) |
| vendor-web | `pte-web/apps/vendor-web/features/scoretemplate/components/ScoreTemplateListView.tsx:236` | error | getScoreTemplateErrorMessage(deleteMutation.error, T.DELETE_ERROR) |
| vendor-web | `pte-web/apps/vendor-web/features/scoretemplate/components/ScoreTemplateListView.tsx:241` | error | getScoreTemplateErrorMessage(cloneMutation.error, T.CLONE_ERROR) |
| vendor-web | `pte-web/apps/vendor-web/features/scoretemplate/components/ScoreTemplateListView.tsx:246` | error | getScoreTemplateErrorMessage(submitApprovalMutation.error, T.NOT_DRAFT_ERROR) |
| vendor-web | `pte-web/apps/vendor-web/features/scoretemplate/components/ScoreTemplateListView.tsx:251` | error | getScoreTemplateErrorMessage(approveMutation.error, T.CONCURRENT_MODIFICATION_ER |
| vendor-web | `pte-web/apps/vendor-web/features/tenancy/components/TenantManagementView.tsx:69` | error | lifecycleError |

## A2 — Lỗi/kết quả submit trong modal, dialog hoặc form (cân nhắc chuyển sang toast) — 57 chỗ

| Ứng dụng | Vị trí | Tone | Nội dung / điều kiện |
|---|---|---|---|
| pte-practice | `pte-practice/features/auth/ChangePasswordForm.tsx:57` | - | t(errorKey) |
| pte-practice | `pte-practice/features/auth/ForgotPasswordForm.tsx:67` | - | t(errorKey) |
| pte-practice | `pte-practice/features/auth/ResetPasswordView.tsx:95` | - | t(errorKey) |
| pte-practice | `pte-practice/features/chat/AssistantNameEditor.tsx:48` | secondary | t("chat.nameSaveError") |
| pte-practice | `pte-practice/features/chat/ChatPanel.tsx:102` | - | t(`chat.errors.${state.errorKey}`) |
| pte-practice | `pte-practice/features/practice/appearance/AppearanceSettings.tsx:102` | - | error |
| pte-practice | `pte-practice/features/settings/AvatarSettings.tsx:37` | - | t("settings.avatarSaveError") |
| pte-practice | `pte-practice/features/settings/PasswordSettings.tsx:95` | - | error |
| tenant-web | `pte-web/apps/tenant-web/features/auth/components/ChangePasswordView.tsx:105` | error | formError |
| tenant-web | `pte-web/apps/tenant-web/features/classes/components/CreateClassModal.tsx:93` | error | error |
| tenant-web | `pte-web/apps/tenant-web/features/classes/components/MergeClassesModal.tsx:118` | error | submitError |
| tenant-web | `pte-web/apps/tenant-web/features/classes/components/SplitClassModal.tsx:110` | error | submitError |
| tenant-web | `pte-web/apps/tenant-web/features/classes/components/TransferStudentModal.tsx:107` | error | errorMessage(transfer.error) |
| tenant-web | `pte-web/apps/tenant-web/features/examStaff/components/AddExamStaffModal.tsx:108` | error | errorMessage(create.error) ?? text.createFailed |
| tenant-web | `pte-web/apps/tenant-web/features/examStaff/detail/components/StaffActionDialogs.tsx:22` | error | actions.error |
| tenant-web | `pte-web/apps/tenant-web/features/examoperations/components/ResetStudentPasswordModal.tsx:80` | error | error |
| tenant-web | `pte-web/apps/tenant-web/features/examoperations/components/RosterCreateControls.tsx:58` | error | errorMessage(error, text.genericError) |
| tenant-web | `pte-web/apps/tenant-web/features/exams/components/AddExamStudentsModal.tsx:97` | error | enrollError |
| tenant-web | `pte-web/apps/tenant-web/features/exams/components/AssignProctorModal.tsx:86` | error | submitError |
| tenant-web | `pte-web/apps/tenant-web/features/hostTemplates/components/BalanceWeightsDialog.tsx:97` | error | errorMessage(error, text.SUGGEST_FAILED) |
| tenant-web | `pte-web/apps/tenant-web/features/hostTemplates/components/BalanceWeightsDialog.tsx:98` | success | text.BALANCE_ALREADY |
| tenant-web | `pte-web/apps/tenant-web/features/hostTemplates/components/HostTemplatesListView.tsx:277` | error | errorMessage(create.error) |
| tenant-web | `pte-web/apps/tenant-web/features/profile/components/OrganizationProfileEditor.tsx:102` | error | error |
| tenant-web | `pte-web/apps/tenant-web/features/profile/components/PersonalProfileEditor.tsx:79` | error | error |
| tenant-web | `pte-web/apps/tenant-web/features/programs/components/CreateProgramModal.tsx:98` | error | error |
| tenant-web | `pte-web/apps/tenant-web/features/studentDetail/components/StudentAccountTab.tsx:61` | error | error |
| tenant-web | `pte-web/apps/tenant-web/features/studentDetail/components/StudentActionDialogs.tsx:19` | error | actions.suspendError |
| tenant-web | `pte-web/apps/tenant-web/features/studentPhoto/components/StudentPhotoEditor.tsx:80` | - | error |
| tenant-web | `pte-web/apps/tenant-web/features/studentSearch/components/ManageStudentsModal.tsx:148` | error | serverIssues.map((issue) => ( |
| tenant-web | `pte-web/apps/tenant-web/features/studentSearch/components/ManageStudentsModal.tsx:170` | error | message |
| tenant-web | `pte-web/apps/tenant-web/features/studentSearch/components/ManageStudentsModal.tsx:241` | warning | photoText.uploadFailedAfterCreate |
| tenant-web | `pte-web/apps/tenant-web/features/supportTickets/components/CreateTicketModal.tsx:109` | error | error |
| tenant-web | `pte-web/apps/tenant-web/features/supportTickets/components/ReportQuestionModal.tsx:73` | error | report.error.message |
| vendor-web | `pte-web/apps/vendor-web/features/aiadmin/components/_PromptRejectDialog.tsx:29` | error | error |
| vendor-web | `pte-web/apps/vendor-web/features/aiadmin/components/_PromptTestPanel.tsx:70` | error | error |
| vendor-web | `pte-web/apps/vendor-web/features/auth/components/ChangePasswordView.tsx:105` | error | formError |
| vendor-web | `pte-web/apps/vendor-web/features/commercialization/components/LicenseCodesView.tsx:599` | error | revealError |
| vendor-web | `pte-web/apps/vendor-web/features/commercialization/components/PlanCatalogView.tsx:390` | error | errorMessage |
| vendor-web | `pte-web/apps/vendor-web/features/commercialization/components/PlanCatalogView.tsx:657` | error | getUserFacingApiErrorMessage(archivePlan.error, T.ERROR) |
| vendor-web | `pte-web/apps/vendor-web/features/commercialization/components/PlanCatalogView.tsx:677` | error | getUserFacingApiErrorMessage(deletePlan.error, T.ERROR) |
| vendor-web | `pte-web/apps/vendor-web/features/commercialization/components/RejectApplicationDialog.tsx:66` | error | errorMessage |
| vendor-web | `pte-web/apps/vendor-web/features/commercialization/components/_ApplicationQuestionModal.tsx:84` | error | getUserFacingApiErrorMessage(save.error, text.SAVE_ERROR) |
| vendor-web | `pte-web/apps/vendor-web/features/licenseGrant/components/_GrantConfirmStep.tsx:144` | error | getUserFacingApiErrorMessage(flow.grant.error, T.ERROR) |
| vendor-web | `pte-web/apps/vendor-web/features/platformUsers/components/_PlatformUserActionDialog.tsx:69` | error | getUserFacingApiErrorMessage(error, T.FORM_ERROR) |
| vendor-web | `pte-web/apps/vendor-web/features/platformUsers/components/_PlatformUserModals.tsx:60` | error | getUserFacingApiErrorMessage(error, T.FORM_ERROR) |
| vendor-web | `pte-web/apps/vendor-web/features/platformUsers/components/_PlatformUserModals.tsx:141` | error | getUserFacingApiErrorMessage(error, T.FORM_ERROR) |
| vendor-web | `pte-web/apps/vendor-web/features/questionbank/components/_ChangeVoiceDialog.tsx:77` | error | T.LISTEN_ERROR |
| vendor-web | `pte-web/apps/vendor-web/features/questionbank/components/_ChangeVoiceDialog.tsx:78` | error | error |
| vendor-web | `pte-web/apps/vendor-web/features/questionbank/components/_QuestionTable.tsx:236` | error | getUserFacingApiErrorMessage(archiveMutation.error, T.STATUS_UPDATE_ERROR) |
| vendor-web | `pte-web/apps/vendor-web/features/questionbank/components/_QuestionTable.tsx:257` | error | getUserFacingApiErrorMessage(deleteMutation.error, T.STATUS_UPDATE_ERROR) |
| vendor-web | `pte-web/apps/vendor-web/features/questiontemplate/components/QuestionTypeEditorModal.tsx:179` | error | getQuestionTypeErrorMessage( mutationError, mode === "create" ? T.CREATE_ERROR : |
| vendor-web | `pte-web/apps/vendor-web/features/scoretemplate/components/ActivateTemplateModal.tsx:51` | error | errorMessage |
| vendor-web | `pte-web/apps/vendor-web/features/scoretemplate/components/ScoreTemplateListView.tsx:274` | error | getScoreTemplateErrorMessage(rejectMutation.error, T.CONCURRENT_MODIFICATION_ERR |
| vendor-web | `pte-web/apps/vendor-web/features/scoretemplate/components/ScoreTemplateListView.tsx:363` | error | createError |
| vendor-web | `pte-web/apps/vendor-web/features/tenancy/components/CreateLoginAccountModal.tsx:74` | error | error |
| vendor-web | `pte-web/apps/vendor-web/features/tenancy/components/CreateTenantModal.tsx:80` | error | error |
| vendor-web | `pte-web/apps/vendor-web/features/tenancy/components/ResetPasswordModal.tsx:83` | error | error |

## B — Lỗi tải dữ liệu / không tìm thấy (giữ, là trạng thái của trang) — 77 chỗ

| Ứng dụng | Vị trí | Tone | Nội dung / điều kiện |
|---|---|---|---|
| packages/ui | `pte-web/packages/ui/src/components/DashboardPanel.tsx:61` | - |  |
| pte-practice | `pte-practice/common/components/ErrorBanner.tsx:15` | - | message |
| pte-practice | `pte-practice/features/chat/ChatPanel.tsx:97` | secondary | t(`chat.errors.${availabilityError}`) |
| pte-practice | `pte-practice/features/home/HomeView.tsx:23` | - | : null} {!isPracticeUnlocked ? |
| pte-practice | `pte-practice/features/mockTests/MockTestListView.tsx:63` | - | ) : null} {state.status === "ready" && state.tests.length === 0 ? |
| pte-practice | `pte-practice/features/practice/PracticeAccessNotice.tsx:19` | - | void refresh()} // The session is kept on an outage, so name the outage instead  |
| pte-practice | `pte-practice/features/progress/ProgressView.tsx:44` | - | void loadProgress()} /> ) : null |
| tenant-web | `pte-web/apps/tenant-web/features/auditLog/components/AuditLogView.tsx:85` | error | errorMessage(error, text.loadFailed) |
| tenant-web | `pte-web/apps/tenant-web/features/auth/components/_RegistrationAddressFields.tsx:37` | error | text.locationLoadFailed |
| tenant-web | `pte-web/apps/tenant-web/features/auth/components/_RegistrationQuestions.tsx:46` | error | text.questionsLoadFailed |
| tenant-web | `pte-web/apps/tenant-web/features/classes/components/ClassDetailView.tsx:24` | error | text.missingContext |
| tenant-web | `pte-web/apps/tenant-web/features/classes/components/ClassDetailView.tsx:47` | error | text.loadFailed |
| tenant-web | `pte-web/apps/tenant-web/features/classes/components/ClassDetailView.tsx:49` | error | text.notFound |
| tenant-web | `pte-web/apps/tenant-web/features/classes/components/ClassRosterTable.tsx:137` | error | errorMessage(error, tf("rosterLoadFailed")) |
| tenant-web | `pte-web/apps/tenant-web/features/classes/components/ClassesSection.tsx:69` | error | t("tenant.classes.loadFailed", CLASSES_SECTION_TEXT.loadFailed) |
| tenant-web | `pte-web/apps/tenant-web/features/commercialization/components/BillingOverviewView.tsx:48` | error | text.accessLoadError |
| tenant-web | `pte-web/apps/tenant-web/features/commercialization/components/BillingOverviewView.tsx:49` | error | text.capacityLoadError |
| tenant-web | `pte-web/apps/tenant-web/features/commercialization/components/OrdersView.tsx:85` | error | text.loadError |
| tenant-web | `pte-web/apps/tenant-web/features/commercialization/components/PaymentStatusView.tsx:41` | error | T.PAYMENT_STATUS_ERROR |
| tenant-web | `pte-web/apps/tenant-web/features/commercialization/components/PlanCatalogView.tsx:46` | error | text.loadFailed |
| tenant-web | `pte-web/apps/tenant-web/features/examoperations/components/LearnersOverview.tsx:82` | error | errorMessage(studentsQuery.error) ?? T.UNABLE_TO_LOAD_FALLBACK |
| tenant-web | `pte-web/apps/tenant-web/features/exams/components/AttemptScoreSummary.tsx:102` | error | t("tenant.attemptScore.error", T.ERROR) |
| tenant-web | `pte-web/apps/tenant-web/features/exams/components/ExamAttendanceTab.tsx:64` | error | text.loadErrorBody |
| tenant-web | `pte-web/apps/tenant-web/features/exams/components/ExamPreviewSurface.tsx:46` | error | errorMessage( preview.error, t("tenant.examQuestions.error", "Unable to load exa |
| tenant-web | `pte-web/apps/tenant-web/features/exams/components/ExaminerAssignmentSection.tsx:244` | error | examinersError |
| tenant-web | `pte-web/apps/tenant-web/features/exams/components/ExaminerAssignmentSection.tsx:245` | error | loadError |
| tenant-web | `pte-web/apps/tenant-web/features/exams/components/ReportPublicationPanel.tsx:115` | error | error |
| tenant-web | `pte-web/apps/tenant-web/features/hostTemplates/components/HostTemplateEditorView.tsx:63` | error | errorMessage(error, text.NOT_FOUND) |
| tenant-web | `pte-web/apps/tenant-web/features/hostTemplates/components/HostTemplatesListView.tsx:165` | error | errorMessage(error, text.LOAD_FAILED) |
| tenant-web | `pte-web/apps/tenant-web/features/profile/components/OrganizationLocationFields.tsx:55` | error | locationError |
| tenant-web | `pte-web/apps/tenant-web/features/programs/components/ProgramDashboard.tsx:17` | error | text.overviewFailed |
| tenant-web | `pte-web/apps/tenant-web/features/programs/components/ProgramDetailView.tsx:33` | error | text.missingOrganization |
| tenant-web | `pte-web/apps/tenant-web/features/programs/components/ProgramDetailView.tsx:61` | error | text.loadFailed |
| tenant-web | `pte-web/apps/tenant-web/features/public/components/HomePlans.tsx:71` | error | HOME_TEXT.plansError |
| tenant-web | `pte-web/apps/tenant-web/features/studentDetail/components/StudentDetailView.tsx:35` | error | getUserFacingApiErrorMessage(detail.error, text.profileLoadFailed) |
| tenant-web | `pte-web/apps/tenant-web/features/studentSearch/components/StudentSearchView.tsx:387` | error | queryError \|\| text.loadFailed |
| tenant-web | `pte-web/apps/tenant-web/features/supportTickets/components/SupportTicketDetailView.tsx:53` | error | t("tenant.support.detail.loadFailed", "Failed to load ticket.") |
| tenant-web | `pte-web/apps/tenant-web/features/supportTickets/components/SupportTicketsView.tsx:170` | error | text.loadFailed |
| vendor-web | `pte-web/apps/vendor-web/features/auditLog/components/AuditEntryDrawer.tsx:30` | error | getUserFacingApiErrorMessage(entry.error, T.CHANGES_FAILED) |
| vendor-web | `pte-web/apps/vendor-web/features/auditLog/components/AuditHistoryPanel.tsx:32` | error | getUserFacingApiErrorMessage(logs.error, T.LOAD_FAILED) |
| vendor-web | `pte-web/apps/vendor-web/features/auditLog/components/PlatformAuditLogView.tsx:89` | error | getUserFacingApiErrorMessage(auditLogs.error, T.LOAD_FAILED) |
| vendor-web | `pte-web/apps/vendor-web/features/batchgeneration/components/BatchDetailView.tsx:31` | error | batchErrorMessage(error, messages, "detailLoadError") |
| vendor-web | `pte-web/apps/vendor-web/features/commercialization/components/AdminApplicationDetailView.tsx:77` | error | message |
| vendor-web | `pte-web/apps/vendor-web/features/commercialization/components/AdminApplicationDetailView.tsx:99` | error | T.NOT_FOUND |
| vendor-web | `pte-web/apps/vendor-web/features/commercialization/components/AdminApplicationsView.tsx:81` | error | T.LOAD_ERROR |
| vendor-web | `pte-web/apps/vendor-web/features/commercialization/components/ApplicationQuestionsSection.tsx:79` | error | text.LOAD_ERROR |
| vendor-web | `pte-web/apps/vendor-web/features/commercialization/components/PlatformSettingsView.tsx:137` | error | T.ERROR |
| vendor-web | `pte-web/apps/vendor-web/features/examstudio/components/TaskTypeBoard.tsx:63` | error | text.BOARD_LOAD_ERROR |
| vendor-web | `pte-web/apps/vendor-web/features/examstudio/components/TemplateBoard.tsx:67` | error | text.BOARD_LOAD_ERROR |
| vendor-web | `pte-web/apps/vendor-web/features/examstudio/components/_KanbanColumn.tsx:151` | error | loadError |
| vendor-web | `pte-web/apps/vendor-web/features/examstudio/components/_QuestionsSection.tsx:107` | error | text.QUESTIONS_ERROR |
| vendor-web | `pte-web/apps/vendor-web/features/licenseGrant/components/_GrantConfirmStep.tsx:35` | error | getUserFacingApiErrorMessage(flow.preview.error, T.ERROR) |
| vendor-web | `pte-web/apps/vendor-web/features/licenseGrant/components/_GrantTenantSearchStep.tsx:25` | error | T.SEARCH_ERROR |
| vendor-web | `pte-web/apps/vendor-web/features/notifications/components/AnnouncementsView.tsx:151` | error | getUserFacingApiErrorMessage(announcements.error) |
| vendor-web | `pte-web/apps/vendor-web/features/platformUsers/components/PlatformUsersView.tsx:32` | error | getUserFacingApiErrorMessage(users.error, T.ERROR) |
| vendor-web | `pte-web/apps/vendor-web/features/questionbank/components/QuestionBankView.tsx:92` | error | T.LOAD_ERROR |
| vendor-web | `pte-web/apps/vendor-web/features/questionbank/components/QuestionDetailView.tsx:94` | error | T.LOAD_ERROR |
| vendor-web | `pte-web/apps/vendor-web/features/questionbank/components/QuestionDetailView.tsx:95` | error | T.NOT_FOUND |
| vendor-web | `pte-web/apps/vendor-web/features/questionbank/components/QuestionEditorForm.tsx:344` | error | E.LOAD_TYPES |
| vendor-web | `pte-web/apps/vendor-web/features/questionbank/components/QuestionEditorView.tsx:58` | error | E.LOAD_QUESTION |
| vendor-web | `pte-web/apps/vendor-web/features/questionbank/components/_ChangeVoiceDialog.tsx:76` | error | T.CATALOG_ERROR |
| vendor-web | `pte-web/apps/vendor-web/features/questionbank/components/_QuestionRevisionCompare.tsx:41` | error | getUserFacingApiErrorMessage(revisions.error, T.LOAD_FAILED) |
| vendor-web | `pte-web/apps/vendor-web/features/questiongeneration/components/LiveGenerationView.tsx:66` | error | text.jobLoadError |
| vendor-web | `pte-web/apps/vendor-web/features/questiongeneration/components/LiveJobPanel.tsx:48` | error | text.jobLoadError |
| vendor-web | `pte-web/apps/vendor-web/features/questiongeneration/components/QuestionReviewPage.tsx:39` | error | generationMessages.jobNotFound |
| vendor-web | `pte-web/apps/vendor-web/features/questiongeneration/components/QuestionReviewPage.tsx:47` | error | generationMessages.jobError |
| vendor-web | `pte-web/apps/vendor-web/features/questiontemplate/components/QuestionTemplateView.tsx:257` | error | T.LOAD_ERROR |
| vendor-web | `pte-web/apps/vendor-web/features/scoretemplate/components/ScoreTemplateDetailView.tsx:56` | error | getScoreTemplateErrorMessage(error, SCORE_TEMPLATE_TEXT.LOAD_ERROR) |
| vendor-web | `pte-web/apps/vendor-web/features/scoretemplate/components/ScoreTemplateEditorView.tsx:106` | error | getScoreTemplateErrorMessage(error, SCORE_TEMPLATE_TEXT.LOAD_ERROR) |
| vendor-web | `pte-web/apps/vendor-web/features/scoretemplate/components/ScoreTemplateEditorView.tsx:116` | error | getScoreTemplateErrorMessage(taskTypesError, SCORE_TEMPLATE_TEXT.TASK_TYPES_LOAD |
| vendor-web | `pte-web/apps/vendor-web/features/scoretemplate/components/ScoreTemplateListView.tsx:228` | error | T.LOAD_ERROR |
| vendor-web | `pte-web/apps/vendor-web/features/scoringrubric/components/_ActivationAcknowledgement.tsx:50` | warning | T.impactError |
| vendor-web | `pte-web/apps/vendor-web/features/supportTickets/components/AdminSupportTicketDetailView.tsx:89` | error | T.NOT_FOUND |
| vendor-web | `pte-web/apps/vendor-web/features/supportTickets/components/AdminSupportTicketsView.tsx:101` | error | loadError |
| vendor-web | `pte-web/apps/vendor-web/features/tenancy/components/SuspendTenantModal.tsx:95` | error | getUserFacingApiErrorMessage(impact.error, T.IMPACT_ERROR) |
| vendor-web | `pte-web/apps/vendor-web/features/tenancy/components/TenantDetailView.tsx:62` | error | getUserFacingApiErrorMessage(tenantQuery.error, T.LOAD_ERROR) |
| vendor-web | `pte-web/apps/vendor-web/features/tenancy/components/TenantLoginAccountSection.tsx:93` | error | accountErrorMessage(loginAccountQuery.error, createLoginText.CONFLICT) ?? T.LOAD |

## C — Lỗi nhập liệu / validation (giữ cạnh ô nhập) — 20 chỗ

| Ứng dụng | Vị trí | Tone | Nội dung / điều kiện |
|---|---|---|---|
| pte-practice | `pte-practice/features/auth/SignInForm.tsx:62` | - | validation.errors.username |
| pte-practice | `pte-practice/features/auth/SignInForm.tsx:80` | - | validation.errors.password |
| pte-practice | `pte-practice/features/home/ExamDateLine.tsx:295` | - | t("examDate.outOfRange") |
| pte-practice | `pte-practice/features/practice/session/FieldWarning.tsx:5` | - | message |
| tenant-web | `pte-web/apps/tenant-web/features/classes/components/_ImportExcelTab.tsx:120` | error | parseError |
| tenant-web | `pte-web/apps/tenant-web/features/examStaff/detail/filters/StaffFilterToolbar.tsx:96` | error | text.dateInvalid |
| tenant-web | `pte-web/apps/tenant-web/features/examoperations/components/RosterRowIssues.tsx:21` | error | text.issuesHint |
| tenant-web | `pte-web/apps/tenant-web/features/exams/components/create-exam/AudienceStep.tsx:99` | error | overCapacityError ? fillTemplate(wizardText.AUDIENCE_OVER_DETAIL, { selected: se |
| tenant-web | `pte-web/apps/tenant-web/features/exams/components/create-exam/AudienceStep.tsx:100` | error | overCapacityError ? fillTemplate(wizardText.AUDIENCE_OVER_DETAIL, { selected: se |
| tenant-web | `pte-web/apps/tenant-web/features/exams/components/create-exam/ExamDetailsStep.tsx:84` | error | templateMessage |
| tenant-web | `pte-web/apps/tenant-web/features/profile/components/OrganizationProfileEditor.tsx:138` | error | validationError |
| tenant-web | `pte-web/apps/tenant-web/features/profile/components/PersonalProfileEditor.tsx:108` | error | validationError |
| tenant-web | `pte-web/apps/tenant-web/features/studentPhoto/components/NewStudentPhotoField.tsx:89` | - | error |
| tenant-web | `pte-web/apps/tenant-web/features/studentSearch/components/_ImportStudentsPanel.tsx:85` | error | parseError |
| vendor-web | `pte-web/apps/vendor-web/features/questiontemplate/components/QuestionTypeEditorModal.tsx:174` | warning | E.INVALID_KEY_FORMAT |
| vendor-web | `pte-web/apps/vendor-web/features/questiontemplate/components/QuestionTypeEditorModal.tsx:176` | warning | E.KEY_ALREADY_USED |
| vendor-web | `pte-web/apps/vendor-web/features/questiontemplate/components/QuestionTypeEditorModal.tsx:177` | warning | E.DISPLAY_NAME_ALREADY_USED |
| vendor-web | `pte-web/apps/vendor-web/features/scoretemplate/components/TemplateCefrDialog.tsx:88` | error | T.CEFR_ERROR |
| vendor-web | `pte-web/apps/vendor-web/features/scoretemplate/components/TemplateTimeFrameDialog.tsx:116` | error | problemText |
| vendor-web | `pte-web/apps/vendor-web/features/skillformula/components/_BlockPalette.tsx:67` | - | format("numberInvalid", { integer: FORMULA_LIMITS.maxNumberIntegerDigits, decima |

## D — Trạng thái, hướng dẫn, cảnh báo nghiệp vụ (giữ) — 93 chỗ

| Ứng dụng | Vị trí | Tone | Nội dung / điều kiện |
|---|---|---|---|
| tenant-web | `pte-web/apps/tenant-web/features/aboutPte/components/AboutVietnam.tsx:64` | warning | > {copy.vietnam.caveat.before |
| tenant-web | `pte-web/apps/tenant-web/features/aboutPte/components/ScoringFlow.tsx:121` | warning | flow.simplifications.map((item) => ( |
| tenant-web | `pte-web/apps/tenant-web/features/classes/components/NonActiveTargetConfirm.tsx:30` | warning | tf("nonActiveBody", values) |
| tenant-web | `pte-web/apps/tenant-web/features/classes/components/PendingClassAssignmentBanner.tsx:29` | warning | text.recoveryText |
| tenant-web | `pte-web/apps/tenant-web/features/classes/components/TransferStudentModal.tsx:116` | warning | tf("pendingEnrollmentText") |
| tenant-web | `pte-web/apps/tenant-web/features/commercialization/components/CheckoutView.tsx:73` | warning | text.SELECT_ACTIVE_PLAN |
| tenant-web | `pte-web/apps/tenant-web/features/commercialization/components/CheckoutView.tsx:75` | info | text.PENDING_TEXT} {pendingOrder.paymentLinkUrl && ( |
| tenant-web | `pte-web/apps/tenant-web/features/commercialization/components/PaymentStatusView.tsx:44` | info | selectedOrderId ? T.ORDER_UNAVAILABLE : T.NO_ORDER_SELECTED |
| tenant-web | `pte-web/apps/tenant-web/features/commercialization/components/PaymentStatusView.tsx:89` | info | T.PENDING_STATUS_NOTICE |
| tenant-web | `pte-web/apps/tenant-web/features/commercialization/components/PaymentStatusView.tsx:94` | success | T.PAYMENT_CONFIRMED |
| tenant-web | `pte-web/apps/tenant-web/features/commercialization/components/QuotaView.tsx:56` | warning | T.CAPACITY_ALMOST_FULL}{" " |
| tenant-web | `pte-web/apps/tenant-web/features/commercialization/components/QuotaView.tsx:64` | info | T.ROSTER_IMPORT_NOTICE |
| tenant-web | `pte-web/apps/tenant-web/features/examStaff/components/ExamStaffView.tsx:26` | error | t("tenant.examStaff.loadFailed", EXAM_STAFF_TEXT.loadFailed) |
| tenant-web | `pte-web/apps/tenant-web/features/examStaff/components/ExamStaffView.tsx:27` | info | text.syncing |
| tenant-web | `pte-web/apps/tenant-web/features/examStaff/detail/components/StaffAccountTab.tsx:23` | info | text.sharedAccountLocked |
| tenant-web | `pte-web/apps/tenant-web/features/examiner/ExaminerAttemptDetailView.tsx:50` | warning | getExaminerBlockingText(T, workflow.blockingReason) |
| tenant-web | `pte-web/apps/tenant-web/features/examiner/components/DecisionPanel.tsx:31` | warning | text.CARRIED_OVER_HINT |
| tenant-web | `pte-web/apps/tenant-web/features/examiner/components/DecisionPanel.tsx:32` | warning | text.STALE_REFERENCE_WARNING |
| tenant-web | `pte-web/apps/tenant-web/features/examiner/components/ExaminerAttemptHeader.tsx:45` | warning | T.PUBLISHED_WARNING |
| tenant-web | `pte-web/apps/tenant-web/features/examiner/components/ExaminerTraitFields.tsx:30` | warning | text.missingAi |
| tenant-web | `pte-web/apps/tenant-web/features/examiner/components/ExaminerTraitFields.tsx:50` | warning | trace.gateTriggeredBy |
| tenant-web | `pte-web/apps/tenant-web/features/examoperations/components/EnrollmentConflictNotice.tsx:20` | warning | T.SUMMARY(conflicts.length) |
| tenant-web | `pte-web/apps/tenant-web/features/examoperations/components/RosterColumnWarnings.tsx:22` | warning | hasMissing && |
| tenant-web | `pte-web/apps/tenant-web/features/exams/components/ExamAttendanceTab.tsx:58` | warning | text.closedBannerBody |
| tenant-web | `pte-web/apps/tenant-web/features/exams/components/ExamEditForm.tsx:268` | info | t("tenant.examDetails.readyStatusHelp", EXAM_EDITOR_TEXT.READY_STATUS_HELP) |
| tenant-web | `pte-web/apps/tenant-web/features/exams/components/ExamInformationPanel.tsx:163` | info | t("tenant.examDetails.readOnlyHelp", EXAM_EDITOR_TEXT.READ_ONLY_HELP) |
| tenant-web | `pte-web/apps/tenant-web/features/exams/components/ExamParticipantsTab.tsx:60` | warning | lockedNotice |
| tenant-web | `pte-web/apps/tenant-web/features/exams/components/ExamPreviewSurface.tsx:40` | info | t("tenant.examQuestions.unavailable", "Published exam questions are not availabl |
| tenant-web | `pte-web/apps/tenant-web/features/exams/components/ExamPreviewSurface.tsx:53` | info | t("tenant.examQuestions.unavailable", "Published exam questions are not availabl |
| tenant-web | `pte-web/apps/tenant-web/features/exams/components/ExamPreviewSurface.tsx:57` | info | t("tenant.examQuestions.empty", "No questions are available for this exam.") |
| tenant-web | `pte-web/apps/tenant-web/features/exams/components/ExamScheduleTimingGuard.tsx:84` | warning | alertDescription |
| tenant-web | `pte-web/apps/tenant-web/features/exams/components/ExaminerAssignmentSection.tsx:248` | warning | text.requiresClosed |
| tenant-web | `pte-web/apps/tenant-web/features/exams/components/ExaminerAssignmentSection.tsx:250` | success | text.lockedNotice |
| tenant-web | `pte-web/apps/tenant-web/features/exams/components/ProctorAssignmentSection.tsx:82` | warning | assignLockedNotice |
| tenant-web | `pte-web/apps/tenant-web/features/exams/components/ReportPublicationPanel.tsx:97` | warning | text.closeBeforeReadiness |
| tenant-web | `pte-web/apps/tenant-web/features/exams/components/ReportPublicationPanel.tsx:98` | warning | text.locked |
| tenant-web | `pte-web/apps/tenant-web/features/exams/components/ReportPublicationPanel.tsx:134` | success | text.allReady(preflight.data.submittedAttemptCount) |
| tenant-web | `pte-web/apps/tenant-web/features/exams/components/ReportPublicationPanel.tsx:136` | warning | `${text.cannotPublish}: ${text.attemptsReady( preflight.data.readyAttemptCount,  |
| tenant-web | `pte-web/apps/tenant-web/features/exams/components/ScoringOverviewPanel.tsx:36` | warning | t( |
| tenant-web | `pte-web/apps/tenant-web/features/exams/components/create-exam/AudienceStep.tsx:62` | warning | fillTemplate(wizardText.BUSY_SELECTED, { count: busySelectedCount }) |
| tenant-web | `pte-web/apps/tenant-web/features/exams/components/create-exam/ExamDetailsStep.tsx:130` | - | selectedSubscription.maxStudentsPerSession ? "warning" : "info"}> |
| tenant-web | `pte-web/apps/tenant-web/features/hostDashboard/components/SeatUsageBlock.tsx:42` | warning | messages.usageNearLimit |
| tenant-web | `pte-web/apps/tenant-web/features/hostDashboard/components/SubscriptionBlock.tsx:59` | warning | messages.usageExpiringSoon |
| tenant-web | `pte-web/apps/tenant-web/features/hostTemplates/components/BalanceWeightsDialog.tsx:101` | info | text.MANUAL_NOTE |
| tenant-web | `pte-web/apps/tenant-web/features/hostTemplates/components/HostTemplateEditorView.tsx:204` | info | text.READ_ONLY |
| tenant-web | `pte-web/apps/tenant-web/features/hostTemplates/components/HostTemplateEditorView.tsx:206` | warning | text.NO_TASKS |
| tenant-web | `pte-web/apps/tenant-web/features/proctor/components/ProctorSessionInfoCard.tsx:63` | warning | getAttendanceBlockingMessage(attendance.sessionBlockingReason, attendanceText) |
| tenant-web | `pte-web/apps/tenant-web/features/proctor/components/RecordAttendanceModal.tsx:171` | warning | text.discrepancyPrefix |
| tenant-web | `pte-web/apps/tenant-web/features/proctor/components/RecordAttendanceModal.tsx:190` | warning | errorMessage |
| tenant-web | `pte-web/apps/tenant-web/features/public/components/HomePlans.tsx:73` | info | HOME_TEXT.plansEmpty |
| tenant-web | `pte-web/apps/tenant-web/features/studentSearch/components/ClassBlockedAlert.tsx:18` | warning | classBlockedLabel(status, className) |
| tenant-web | `pte-web/apps/tenant-web/features/studentSearch/components/LockedFilterBanner.tsx:20` | info | lockedFilterBannerLabel(className)} {" " |
| tenant-web | `pte-web/apps/tenant-web/features/studentSearch/components/StudentSearchView.tsx:389` | info | text.syncing |
| tenant-web | `pte-web/apps/tenant-web/features/studentSearch/components/_CreationResult.tsx:20` | - | 0 ? "success" : "warning"}> {result.created.length > 0 ? MANAGE_STUDENTS_TEXT.ac |
| tenant-web | `pte-web/apps/tenant-web/features/userManagement/components/GeneratedCredentialsModal.tsx:34` | success | credentials.email ? T.emailDelivery(credentials.email) : T.noEmailDelivery |
| vendor-web | `pte-web/apps/vendor-web/features/aiadmin/components/_AiHealthBanner.tsx:22` | - | troubled.map((binding) => ( |
| vendor-web | `pte-web/apps/vendor-web/features/aiadmin/components/_PromptProposalPanel.tsx:36` | warning | fill(copy.RETURNED_BECAUSE, { reason: proposal.rejectionReason }) |
| vendor-web | `pte-web/apps/vendor-web/features/aiadmin/components/_PromptTestPanel.tsx:57` | warning | copy.TEST_SCOPE |
| vendor-web | `pte-web/apps/vendor-web/features/aiadmin/components/_PromptWorkspace.tsx:179` | warning | copy.DIFF_UNSAVED |
| vendor-web | `pte-web/apps/vendor-web/features/auditLog/components/AuditChangeDiff.tsx:29` | info | T.TRUNCATED |
| vendor-web | `pte-web/apps/vendor-web/features/batchgeneration/components/_BatchDetailContent.tsx:128` | warning | `${messages.summaryFailure}: ${failureLabel(batch.failureCode, locale === "vi" ? |
| vendor-web | `pte-web/apps/vendor-web/features/commercialization/components/LicenseCodesView.tsx:322` | info | T.STALE_DATA |
| vendor-web | `pte-web/apps/vendor-web/features/commercialization/components/PlanCatalogView.tsx:392` | warning | T.STALE_VERSION_DESCRIPTION |
| vendor-web | `pte-web/apps/vendor-web/features/examstudio/components/_TemplateSection.tsx:34` | info | text.IN_TEMPLATE_OFF |
| vendor-web | `pte-web/apps/vendor-web/features/examstudio/components/_TemplateSection.tsx:65` | warning | fill(text.POOL_SHORT, { available: tile.available, missing: tile.required - tile |
| vendor-web | `pte-web/apps/vendor-web/features/licenseGrant/components/_GrantConfirmStep.tsx:118` | info | T.CONFIRM_HINT |
| vendor-web | `pte-web/apps/vendor-web/features/licenseGrant/components/_GrantConfirmStep.tsx:142` | warning | T.CAPACITY_WARNING |
| vendor-web | `pte-web/apps/vendor-web/features/licenseGrant/components/_GrantDetailsStep.tsx:44` | warning | T.CAPACITY_WARNING |
| vendor-web | `pte-web/apps/vendor-web/features/notifications/components/AnnouncementsView.tsx:154` | warning | T.CONFLICT_TEXT |
| vendor-web | `pte-web/apps/vendor-web/features/platformUsers/components/_PlatformUserModals.tsx:77` | info | T.PASSWORD_AUTO_GENERATED |
| vendor-web | `pte-web/apps/vendor-web/features/questionbank/components/QuestionEditorView.tsx:60` | warning | E.PENDING_APPROVAL |
| vendor-web | `pte-web/apps/vendor-web/features/questionbank/components/QuestionEditorView.tsx:61` | warning | E.ARCHIVED |
| vendor-web | `pte-web/apps/vendor-web/features/questiongeneration/components/LiveGenerationView.tsx:117` | info | text.readyToSave |
| vendor-web | `pte-web/apps/vendor-web/features/questiongeneration/components/_GenerationDialogNotices.tsx:30` | warning | messages.batchDisabled |
| vendor-web | `pte-web/apps/vendor-web/features/questiongeneration/components/_GenerationDialogNotices.tsx:32` | warning | messages.alreadyRunning}{" "} {openBatch ? ( |
| vendor-web | `pte-web/apps/vendor-web/features/questiongeneration/components/_GenerationMatrix.tsx:158` | warning | messages.noTaskTypes |
| vendor-web | `pte-web/apps/vendor-web/features/questiongeneration/components/_GenerationMatrixToolbar.tsx:179` | warning | formatMessage(messages.presetOverCap, { total: state.overCapTotal, cap }) |
| vendor-web | `pte-web/apps/vendor-web/features/questiontemplate/components/QuestionTypeEditorModal.tsx:165` | info | mode === "create" ? E.CREATE_NOTICE : runtimeLocked ? E.RUNTIME_LOCKED_NOTICE |
| vendor-web | `pte-web/apps/vendor-web/features/scoretemplate/components/ScoreTemplateDetailView.tsx:101` | warning | template.rejectionReason |
| vendor-web | `pte-web/apps/vendor-web/features/scoretemplate/components/ScoreTemplateEditorView.tsx:122` | warning | SCORE_TEMPLATE_TEXT.NOT_DRAFT_ERROR |
| vendor-web | `pte-web/apps/vendor-web/features/scoringrubric/components/RubricVersionEditor.tsx:84` | warning | T.pending |
| vendor-web | `pte-web/apps/vendor-web/features/scoringrubric/components/RubricVersionEditor.tsx:85` | warning | T.readonly |
| vendor-web | `pte-web/apps/vendor-web/features/scoringrubric/components/RubricVersionEditor.tsx:86` | warning | version.rejectionReason |
| vendor-web | `pte-web/apps/vendor-web/features/scoringrubric/components/_ActivationAcknowledgement.tsx:46` | info | T.scopeWarning |
| vendor-web | `pte-web/apps/vendor-web/features/scoringrubric/components/_ActivationAcknowledgement.tsx:51` | warning | formatPoints(T.bigSwing, biggest) |
| vendor-web | `pte-web/apps/vendor-web/features/scoringsimulator/components/_CalculationSteps.tsx:65` | warning | fill(T.stepGate, { trait: traitLabel(gateTriggeredBy) }) |
| vendor-web | `pte-web/apps/vendor-web/features/scoringsimulator/components/_SimulationTrace.tsx:129` | warning | traitLabel(gate)}: {T.gateReason |
| vendor-web | `pte-web/apps/vendor-web/features/scoringsimulator/components/_SkillCalculationSteps.tsx:81` | info | failure |
| vendor-web | `pte-web/apps/vendor-web/features/scoringsimulator/components/_SkillScoreCards.tsx:45` | info | T.noOverall |
| vendor-web | `pte-web/apps/vendor-web/features/skillformula/components/SkillFormulaView.tsx:52` | - | M.pendingNote |
| vendor-web | `pte-web/apps/vendor-web/features/tenancy/components/SuspendTenantModal.tsx:97` | warning | impactData.activeSubscriptionCount === 0 ? ( T.IMPACT_NONE ) : ( |
| vendor-web | `pte-web/apps/vendor-web/features/tenancy/components/TenantLoginAccountSection.tsx:110` | error | T.AMBIGUOUS_TARGET |
| vendor-web | `pte-web/apps/vendor-web/features/tenancy/components/_TenantGeneralFields.tsx:111` | info | T.CAPACITY_NOTE |

## E — Lỗi media, thiết bị, kết quả chấm của một câu (giữ) — 21 chỗ

| Ứng dụng | Vị trí | Tone | Nội dung / điều kiện |
|---|---|---|---|
| pte-practice | `pte-practice/features/deviceCheck/DeviceCheckDialog.tsx:166` | - | t("deviceCheck.micDenied") |
| pte-practice | `pte-practice/features/deviceCheck/DeviceCheckDialog.tsx:182` | - | error |
| pte-practice | `pte-practice/features/deviceCheck/DeviceCheckDialog.tsx:296` | - | t("deviceCheck.keyboardVietnamese") |
| pte-practice | `pte-practice/features/practice/ReviewRecordingPlayer.tsx:47` | - | t("review.playbackError") |
| pte-practice | `pte-practice/features/practice/ScoreView.tsx:60` | - | t("score.failed") |
| pte-practice | `pte-practice/features/practice/renderers/PromptMedia.tsx:50` | - | t("score.mediaUnavailable") |
| pte-practice | `pte-practice/features/practice/renderers/SpeakingRecorder.tsx:266` | - | t(`session.recording_${issue}` as TranslationKey) |
| pte-practice | `pte-practice/features/practice/renderers/SpeakingRecorder.tsx:275` | - | t("deviceCheck.micDenied") |
| pte-practice | `pte-practice/features/practice/renderers/SpeakingRecorder.tsx:292` | - | message |
| pte-practice | `pte-practice/features/practice/timed/TimedTaskFrame.tsx:109` | - | t("timed.micFailed") |
| tenant-web | `pte-web/apps/tenant-web/features/aboutPte/components/_LabScoreboard.tsx:49` | - | text.failed |
| tenant-web | `pte-web/apps/tenant-web/features/aboutPte/components/_StepSimulation.tsx:61` | - | text.lab.failed |
| tenant-web | `pte-web/apps/tenant-web/features/aiScore/AiScoreDetail.tsx:45` | error | text.failureTitle} {ai.failureReason ? ` · ${text.failureReasonOf(ai.failureReas |
| tenant-web | `pte-web/apps/tenant-web/features/examiner/components/AnswerContentRenderer.tsx:82` | error | T.AUDIO_FAILED |
| tenant-web | `pte-web/apps/tenant-web/features/examiner/components/AnswerContentRenderer.tsx:134` | error | T.IMAGE_FAILED |
| tenant-web | `pte-web/apps/tenant-web/features/examiner/components/DecisionPanel.tsx:34` | error | text.MEDIA_ERROR_WARNING |
| tenant-web | `pte-web/apps/tenant-web/features/examiner/components/DecisionPanel.tsx:35` | error | answer.blockingReason ? getExaminerBlockingText(text, answer.blockingReason) : t |
| tenant-web | `pte-web/apps/tenant-web/features/examiner/components/ResponseRenderer.tsx:55` | error | T.AUDIO_UNAVAILABLE |
| tenant-web | `pte-web/apps/tenant-web/features/examiner/components/ResponseRenderer.tsx:68` | error | T.AUDIO_FAILED |
| tenant-web | `pte-web/apps/tenant-web/features/exams/components/AnswerDetailModal.tsx:127` | warning | text.audioUnavailable |
| tenant-web | `pte-web/apps/tenant-web/features/exams/components/AnswerDetailModal.tsx:180` | warning | text.unrecognized |
