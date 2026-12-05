"""Regroup the per-report draw.io files into one multi-tab file per diagram type.

    python -I tools/group_diagrams.py

Reads Diagram/Report N.drawio (the source of truth) and rewrites Diagram-by-type/<type>.drawio.
Each tab is copied byte for byte; only the <mxfile> wrapper is new. Edit the per-report files,
then rerun this script. A tab that matches no rule goes to other.drawio and is reported.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "Diagram"
TARGET = ROOT / "Diagram-by-type"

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
    ("erd", r"\berd\b"),
    ("class", r"class diagram"),
    ("sequence", r"sequence diagram"),
]
DIAGRAM_RE = re.compile(r"<diagram\b[^>]*>.*?</diagram>", re.S)


def group_of(name: str) -> str:
    key = name.strip().lower()
    return next((group for group, pattern in RULES if re.search(pattern, key)), "other")


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    groups: dict[str, list[str]] = {}
    seen_ids: set[str] = set()
    for source in sorted(SOURCE.glob("*.drawio")):
        for tab in DIAGRAM_RE.findall(source.read_text(encoding="utf-8")):
            name = re.search(r'name="([^"]*)"', tab).group(1)
            tab_id = re.search(r'id="([^"]*)"', tab).group(1)
            if tab_id in seen_ids:
                print(f"ERROR duplicate tab id {tab_id} ({source.name}: {name})")
                return 1
            seen_ids.add(tab_id)
            group = group_of(name)
            if group == "other":
                print(f"WARN  no rule for tab \"{name}\" in {source.name}; written to other.drawio")
            groups.setdefault(group, []).append(tab)

    TARGET.mkdir(exist_ok=True)
    for stale in TARGET.glob("*.drawio"):
        stale.unlink()
    order = [g for g, _ in RULES] + ["other"]
    for group in sorted(groups, key=order.index):
        tabs = groups[group]
        body = "\n".join("  " + t for t in tabs)
        xml = f'<mxfile host="app.diagrams.net" pages="{len(tabs)}">\n{body}\n</mxfile>\n'
        (TARGET / f"{group}.drawio").write_text(xml, encoding="utf-8", newline="\n")
        print(f"{group}.drawio: {len(tabs)} tabs")
    print(f"{sum(map(len, groups.values()))} tabs in {len(groups)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
