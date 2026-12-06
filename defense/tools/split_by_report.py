"""Split each report's draw.io file into one multi-tab file per diagram type.

    python -I tools/split_by_report.py

Diagram/Report 1.drawio      -> Diagram/report1/<type>.drawio
Diagram/report04_edit.drawio -> Diagram/report4/<type>.drawio
A tab goes to the type of the first rule in RULES that matches its name. Tabs are copied byte for byte.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

# (output file, regex on the tab name). The first matching rule wins; order matters.
RULES = [
    ("mind-map", r"^mind map$"),
    ("project-estimation", r"^(man-days|wbs)$"),
    ("process", r"(development process|quality management|code management)"),
    ("context", r"context diagram"),
    ("use-case", r"use case"),
    ("state-machine", r"lifecycle$|state machine|state diagram"),
    ("activity", r"workflows|activity"),
    ("screen-flow", r"screens? flow"),
    ("domain-model", r"domain model|^fig-3-4"),
    ("architecture", r"system architecture"),
    ("package", r"package diagram"),
    ("erd", r"\berd\b|entity relationship"),
    ("class", r"class diagram"),
    ("sequence", r"sequence diagram"),
]
DIAGRAM_RE = re.compile(r"<diagram\b[^>]*>.*?</diagram>", re.S)


def group_of(name: str) -> str:
    key = name.strip().lower()
    return next((group for group, pattern in RULES if re.search(pattern, key)), "other")

ROOT = Path(__file__).resolve().parent.parent / "Diagram"
SOURCES = {
    "report1": "Report 1.drawio",
    "report2": "Report 2.drawio",
    "report3": "Report 3.drawio",
    "report4": "report04_edit.drawio",
}
GENERATED = ROOT.parent / "Diagram-generated"
# Files that replace a type of a report (the generated, reviewed versions): (file, tabs to keep).
OVERRIDES = {
    ("report3", "context"): (GENERATED / "context-diagram.drawio", r""),
    ("report3", "use-case"): (GENERATED / "use-case.drawio", r""),
    ("report4", "erd"): (GENERATED / "erd.drawio", r'name="Figure '),
}
SKIP = re.compile(r"^(Bản sao của|Copy of) ", re.I)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    order = [g for g, _ in RULES] + ["other"]
    for folder, src in SOURCES.items():
        groups: dict[str, list[str]] = {}
        for tab in DIAGRAM_RE.findall((ROOT / src).read_text(encoding="utf-8")):
            name = re.search(r'name="([^"]*)"', tab).group(1)
            if SKIP.search(name):
                print(f"SKIP  {folder}: duplicate tab \"{name}\"")
                continue
            group = group_of(name)
            if group == "other":
                print(f"WARN  {folder}: no rule for \"{name}\"; written to other.drawio")
            groups.setdefault(group, []).append(tab)
        for (f, group), (path, keep) in OVERRIDES.items():
            if f == folder:
                groups[group] = [t for t in DIAGRAM_RE.findall(path.read_text(encoding="utf-8")) if re.search(keep, t[:300])]
        out = ROOT / folder
        out.mkdir(exist_ok=True)
        for stale in out.glob("*.drawio"):
            stale.unlink()
        for group in sorted(groups, key=order.index):
            tabs = groups[group]
            body = "\n".join("  " + t for t in tabs)
            xml = f'<mxfile host="app.diagrams.net" pages="{len(tabs)}">\n{body}\n</mxfile>\n'
            (out / f"{group}.drawio").write_text(xml, encoding="utf-8", newline="\n")
        print(f"{folder}: " + ", ".join(f"{g} {len(t)}" for g, t in sorted(groups.items(), key=lambda kv: order.index(kv[0]))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
