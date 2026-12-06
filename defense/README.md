# PTE Prep capstone reports

The Word and Excel reports are the source of truth; edit them directly. The draw.io files hold the diagrams embedded in the reports.

| Folder | Contents |
|---|---|
| `Report/` | Reports 1–7 (`.docx`), Report 5 test workbooks and Project Tracking (`.xlsx`). |
| `Diagram/` | draw.io sources, one multi-tab file per report. In `report04_edit.drawio`, every tab is named after its figure caption (`Figure 3.1.1.1 - ...`). |
| `Diagram/report1/` … `report4/` | The diagrams of each report split into one file per type (`use-case`, `class`, `sequence`, `erd`, ...). Generated: do not edit; run `python -I tools/split_by_report.py` after changing `Diagram/` or `Diagram-generated/`. |
| `tools/check_reports.py` | Checks the reports and diagrams (below). Python 3.10+, standard library only. |
| `tools/class_diagram/` | Generates Report 4 class diagrams from the Java code (`generate.py`, one JSON spec per figure in `specs/`) into `Diagram-generated/`; `verify.py` checks that no edge crosses a box or another edge and no label overlaps. |
| `tools/context_diagram/` | Generates the Report 3 context diagram from `spec.json` into `Diagram-generated/context-diagram.drawio`. |
| `tools/drawio/` | `drawio.mjs` (Node.js) to inspect, validate and open `.drawio` files, plus the editing rules in `SKILL.md`. Adapted from the SmartDroneInspection-Docs toolkit. |

## Checking the reports

Close the files in Word first, then run from this folder:

```powershell
python -I tools/check_reports.py                  # all checks
python -I tools/check_reports.py --strict         # also list captions never mentioned in the text
python -I tools/check_reports.py --drawio-verbose  # also list draw.io overlaps and crossing edges (noisy)
python -I tools/check_reports.py --no-drawio      # without Node.js
python -I tools/check_reports.py --json
```

The exit code is 1 when there is at least one `ERROR`.

| Check | Level | Finds |
|---|---|---|
| `caption-duplicate` | ERROR | The same `Figure`/`Table` number used for two captions. |
| `caption-reference` | ERROR | Text says "Figure 3.4" but no such caption exists. |
| `image` | ERROR | An embedded image whose file is missing from the `.docx`. |
| `cell-error` | ERROR | `#REF!`, `#N/A`, ... in an `.xlsx` cell. |
| `drawio` | ERROR | Broken draw.io XML: duplicate IDs, missing parents, edges without source or target. |
| `caption-order` | WARN | Caption numbers that go backwards. |
| `diagram-sync` | WARN | A `Report 4.drawio` tab whose name differs from the caption in `Report 4.docx`, or has no caption. |
| `heading` | WARN | Empty heading paragraphs and jumps of more than one heading level. |
| `placeholder` | WARN | `TBD`, `TODO`, `FIXME`, `XXX`, `???`, `Error! Reference source not found`. |
| `caption-style` | INFO | Captions in one report mixing separators (`-`, `:`, `.`). |

Captions are detected as a paragraph starting with `Figure`/`Table` (or `Hình`/`Bảng`), a number, a separator and a title, e.g. `Figure 3.1.1.1 - Class diagram: ...`. A sentence such as `Figure 1.1 shows ...` counts as a mention, not as a caption. Table-of-contents lines are ignored.

## Working with diagrams

```powershell
node tools/drawio/drawio.mjs info  "Diagram/Report 4.drawio"                # list tabs
node tools/drawio/drawio.mjs check "Diagram/Report 4.drawio" --verbose      # validate one file
node tools/drawio/drawio.mjs extract "Diagram/Report 4.drawio" --page "Figure 2.1 - Conceptual ERD of PTE Prep"
node tools/drawio/drawio.mjs open  "Diagram/Report 4.drawio"                # open all tabs in app.diagrams.net
```

After editing a file in `Diagram/` or `Diagram-generated/`, regenerate the per-report, per-type files:

```powershell
python -I tools/split_by_report.py
```

A new tab is placed by its name (rules in `RULES` at the top of the script); a tab that matches no rule goes to `other.drawio` and the script prints a warning. The Report 3 context and use case files come from `Diagram-generated/` (`OVERRIDES` in the script).

When you add a figure to Report 4, name the new tab exactly like its caption so that `diagram-sync` can check it.
