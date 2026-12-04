# pte-doc

Plans, architecture, reports and reference data for the PTE platform.

| Folder | Contents |
|---|---|
| `projects/plans/<author>-<slug>/` | Feature plans: `plan.md` + `phase-XX-<name>.md`. Author is `hung`, `ninh`, `phat` or `quang`. |
| `projects/architecture/` | ADRs, ERD and the redraw guide. |
| `projects/pte-org-srs/` | SRS brainstorm and spec. |
| `projects/runbooks/` | Rollout runbooks. |
| `projects/templates/` | Capstone report and SRS/SDD/STD templates. |
| `projects/fixtures/` | Question media fixtures. |
| `plans/reports/` | All brainstorm, review and verification reports, named `YYMMDD-<topic>-<report-type>.md`. Evidence goes in `plans/reports/assets/<report-name>/`. |
| `report/` | Capstone reports 3–6 and their DOCX exports. |
| `scoring/` | Scoring formulas and AI scoring logic. |
| `prompts/` | AI question-generation prompts, one per task type. |
| `design/` | UI mockups, reviews and Stitch screen exports. |
| `data/` | Question bank source data and import files. |
| `sample-imports/` | Student roster import samples (Excel). |
| `tools/` | Data and report generation scripts. |

New plans go in `projects/plans/`, and every report goes in `plans/reports/`. Do not create a new top-level folder.
