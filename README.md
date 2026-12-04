# pte-doc

Plans, architecture, reports and reference data for the PTE platform.

| Folder | Contents |
|---|---|
| `plans/<author>-<slug>/` | Feature plans: `plan.md` + `phase-XX-<name>.md`. Author is `hung`, `ninh`, `phat` or `quang`. |
| `projects/architecture/` | ADRs. Diagrams (domain map, conceptual/logical ERD, state machines) live in `diagram/`, with the redraw guide and `gen_erd.py`. |
| `projects/runbooks/` | Rollout runbooks. |
| `projects/templates/` | Capstone report and SRS/SDD/STD templates. |
| `projects/architecture/contracts/` | Cross-repo payload contracts (e.g. Listening answer payload). |
| `defense/` | Capstone reports 1–7 (`.docx`/`.xlsx`), their draw.io diagrams and the report checker; see `defense/README.md`. |
| `reports/` | All brainstorm, review and verification reports, named `YYMMDD-<topic>-<report-type>.md`. Evidence goes in `reports/assets/<report-name>/`. |
| `scoring/` | Scoring formulas and AI scoring logic. |
| `prompts/` | AI question-generation prompts, one per task type. |
| `design/` | UI mockups, reviews and Stitch screen exports. |
| `data/` | Question bank source data and imports, question media fixtures (`question-media/`) and Student roster import samples (`student-import-samples/`). |
| `tools/` | Data and report generation scripts. |

New plans go in `plans/`, and every report goes in `reports/`. Do not create a new top-level folder.
