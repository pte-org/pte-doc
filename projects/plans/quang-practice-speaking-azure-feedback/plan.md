# Practice speaking: Azure hears, a model only writes feedback

Author: quang · Created: 2026-12-03 · Status: ✅ done (not committed)

## Problem

Practice speaking bound to an OpenAI-compatible model sends the recording and the passage to that model, which
transcribes, judges Pronunciation / Oral Fluency and writes feedback. Measured on 2026-12-03 (spikes in
`scoring/internal/vendor/*SpikeTest`):

- Codex models (`cx/gpt-5.6-*`, `cx/gpt-6-*`) and the `Capstone` / `Capstone-backup` combos do not hear audio:
  real speech returns an empty transcript; silence sometimes returns the passage (97-100 points).
- A model that hears (`mmf/mimo-auto`) still copied the passage for silent recordings (bug report: 95/100).
- The exam path (Azure hears, a model reads only text) scored every silent case 0.

## Decision

Practice speaking scores exactly like the exam: Azure Speech hears and bands Pronunciation / Oral Fluency; Content is
counted by code (Read Aloud, Repeat Sentence, Answer Short Question) or judged by the model on Azure's transcript
(Describe Image, Re-tell Lecture, Respond to a Situation, Summarize Group Discussion). Every AI-scored practice answer
carries feedback: when the scorer wrote none, one more text-only model call writes feedback, tips and per-trait
reasons from the transcript and the scores. That call never changes a score. Silence gets a fixed "no speech heard"
feedback without a model call. Feedback language follows the learner's setting (`FeedbackLanguage`).

## Phases

| # | Phase | Status |
|---|---|---|
| 1 | Router: a model binding for practice speaking runs the exam path, the model reading text only | ✅ |
| 2 | `PracticeFeedbackWriter` + `PRACTICE_FEEDBACK_<TASK>` prompts (stored, editable, seeded) | ✅ |
| 3 | Remove the model-audio scorer and its `PRACTICE_AUDIO_*` prompts; vendor-web prompt page keys | ✅ |
| 4 | Tests (silence, speech, feedback language, feedback failure), full suite, Docker rebuild, report | ✅ |

## Constraints

- Scores of practice answers must equal what the exam scorers give for the same recording and rubric version.
- A feedback call that fails or returns no real text ("...", punctuation only) is retried, then fails the scoring
  retryably; the score is never stored without feedback.
- Azure for practice comes from the practice speaking binding when it is Azure, else from `SCORING_AUDIO`.
