# Practice: one result screen after a session

Repo: pte-practice · Branch: `hung/fix/practice-session-result` (from `origin/dev` 2624ae7) · Mode: ck:cook --fast
Design: https://claude.ai/artifact/7fBUUXyTSEtxVNADDrRuLf (Main + MockTest artboards)

## Problems
1. On the last question the button read "Tiếp theo" and opened the "Hoàn thành phiên" card, although sending it ends the session.
2. "Nộp bài" (top) skipped that card and opened the review ("Bài làm của bạn"), so the two ways of finishing ended on different screens.
3. A failed AI score only said "Chúng tôi không thể chấm câu trả lời này", with no reason (same gap the committee found in F1).

## Phases
- [x] Phase 1: last question and finish paths [quality: skipped_by_user; decision: user_confirmed_skip]
  - `footer-buttons.ts`: `isLastItem` input, `finishes` output; label "Nộp bài" (not for instant-check questions, which end on the "Tiếp theo" after the check).
  - `PracticeSessionView.tsx`: confirm when skipped questions remain; hide the top "Nộp bài" on the last question; a completed session redirects to the review.
  - `SessionStateCards.tsx`: `SessionCompleteCard` removed (and its CSS).
- [x] Phase 2: merged result screen [quality: skipped_by_user; decision: user_confirmed_skip]
  - `review/SessionResultSummary.tsx` + `review/result-summary.ts`: heading (session name, answered/total, back, practise again, mock "Chấm điểm"), four stat cards for skill/task sessions (average + basis, answered/skipped, awaiting AI, failed). Mock tests keep `EstimatedScores` below.
  - `review-filter.ts`, `ReviewPager.tsx`, `review.css`: new "Chấm lỗi" filter group.
- [x] Phase 3: failure reasons [quality: skipped_by_user; decision: user_confirmed_skip]
  - `scoring-failure.ts`: failure code → message; shown in `ScoreView` under "could not score".

## Checks
- Build Gate: `npx tsc --noEmit` (only the existing `sharp` error in `tests/unit/features/mascot/pip-assets.test.tsx`), eslint on changed files clean.
- Unit tests: not_started — skipped by user (`--fast`); Hung tests by hand.

## Not done (from the design)
- "Chấm tất cả" for a skill session: the API only scores a whole session for mock tests; per-answer "Chấm điểm" stays.
- Mock test detail per question kind (audio player, answer table) already exists in `ReviewAnswerPane`; not redesigned.
