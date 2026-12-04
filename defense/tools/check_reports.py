"""Check the PTE Prep capstone reports (.docx/.xlsx) and their draw.io sources.

Standard library only. Usage (from the repository root):

    python -I tools/check_reports.py              # all checks
    python -I tools/check_reports.py --no-drawio  # skip the draw.io validation (no Node.js)
    python -I tools/check_reports.py --drawio-verbose  # also draw.io overlaps/crossings
    python -I tools/check_reports.py --strict     # also list captions that no paragraph mentions
    python -I tools/check_reports.py --json       # machine-readable output

Exit code 1 when at least one ERROR is found.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import unicodedata
import zipfile
from dataclasses import dataclass, asdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I drops the script folder from sys.path
from report_standards import check_standards  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
REPORT_DIR = ROOT / "Report"
DIAGRAM_DIR = ROOT / "Diagram"
DRAWIO_SCRIPT = ROOT / "tools" / "drawio" / "drawio.mjs"

# draw.io file -> report whose captions must match the tab names ("Figure N - title").
DIAGRAM_SYNC = {"Report 4": "Report 4.docx"}

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
KIND = r"(Figure|Table|Hình|Bảng)"
NUM = r"(\d+(?:\.\d+)*[a-z]?)"
CAPTION_RE = re.compile(rf"^{KIND}\s+{NUM}\s*([-–—:.])\s+(\S.*)$")
MENTION_RE = re.compile(rf"\b{KIND}\s+{NUM}\b")
PLACEHOLDER_RE = re.compile(
    r"(?<![\w-])(TBD|TODO|FIXME|XXX|lorem ipsum)(?![\w-])|\?\?\?|Error! (Reference source not found|Bookmark not defined)",
    re.IGNORECASE,
)


@dataclass
class Finding:
    level: str  # ERROR | WARN | INFO
    file: str
    check: str
    message: str


@dataclass
class Paragraph:
    index: int
    style: str
    text: str
    is_toc: bool


def _text(xml: str) -> str:
    return "".join(re.findall(r"<w:t(?:\s[^>]*)?>([^<]*)</w:t>", xml)).strip()


def _heading_levels(z: zipfile.ZipFile) -> dict[str, int]:
    try:
        styles = z.read("word/styles.xml").decode("utf-8")
    except KeyError:
        return {}
    levels = {}
    for m in re.finditer(r'<w:style [^>]*w:styleId="([^"]+)"[^>]*>(.*?)</w:style>', styles, re.S):
        name = re.search(r'<w:name w:val="([^"]+)"', m.group(2))
        hm = re.fullmatch(r"heading (\d)", name.group(1).lower()) if name else None
        if hm:
            levels[m.group(1)] = int(hm.group(1))
    return levels


def read_paragraphs(z: zipfile.ZipFile) -> list[Paragraph]:
    doc = z.read("word/document.xml").decode("utf-8")
    out = []
    for i, p in enumerate(re.findall(r"<w:p[ >].*?</w:p>", doc, re.S)):
        style = re.search(r'<w:pStyle w:val="([^"]+)"', p)
        style = style.group(1) if style else ""
        is_toc = style.upper().startswith("TOC") or "TableofFigures" in style or "PAGEREF" in p \
            or 'w:anchor="_Toc' in p or ("<w:hyperlink w:anchor=" in p and "<w:tab/>" in p)
        out.append(Paragraph(i, style, _text(p), is_toc))
    return out


def num_key(num: str) -> tuple:
    m = re.fullmatch(r"([\d.]+)([a-z]?)", num)
    return (tuple(int(n) for n in m.group(1).split(".")), m.group(2))


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKC", s).lower()
    return re.sub(r"[\s\-–—:.,()]+", " ", s).strip()


def check_docx(path: Path, strict: bool) -> tuple[list[Finding], dict]:
    f, name = [], path.name
    with zipfile.ZipFile(path) as z:
        paras = read_paragraphs(z)
        heading_level = _heading_levels(z)
        rels = z.read("word/_rels/document.xml.rels").decode("utf-8")
        doc = z.read("word/document.xml").decode("utf-8")
        names = set(z.namelist())

    # Broken embedded images.
    rel_ids = dict(re.findall(r'Id="([^"]+)"[^>]*Target="([^"]+)"', rels))
    for rid in set(re.findall(r'r:embed="([^"]+)"', doc)):
        target = rel_ids.get(rid)
        if target is None or ("word/" + target.lstrip("/") not in names and not target.startswith("http")):
            f.append(Finding("ERROR", name, "image", f"Image relationship {rid} points to a missing part ({target})."))

    captions: dict[tuple[str, str], list[str]] = {}
    order: dict[str, list[tuple[tuple, str]]] = {}
    separators: dict[str, set[str]] = {}
    mentions: set[tuple[str, str]] = set()
    prev_level = 0
    for p in paras:
        if p.is_toc or not p.text:
            if p.style in heading_level and not p.text and not p.is_toc:
                f.append(Finding("WARN", name, "heading", f"Empty heading paragraph #{p.index}."))
            continue
        level = heading_level.get(p.style)
        if level:
            if prev_level and level > prev_level + 1:
                f.append(Finding("WARN", name, "heading",
                                 f"Heading level jumps from {prev_level} to {level}: \"{p.text[:70]}\""))
            prev_level = level
        m = CAPTION_RE.match(p.text)
        if m:
            kind = {"Hình": "Figure", "Bảng": "Table"}.get(m.group(1), m.group(1))
            captions.setdefault((kind, m.group(2)), []).append(m.group(4))
            order.setdefault(kind, []).append((num_key(m.group(2)), m.group(2)))
            separators.setdefault(kind, set()).add(m.group(3))
            rest = p.text[m.end(2):]
        else:
            rest = p.text
        for k, n in MENTION_RE.findall(rest if m else p.text):
            mentions.add(({"Hình": "Figure", "Bảng": "Table"}.get(k, k), n))
        for ph in PLACEHOLDER_RE.finditer(p.text):
            f.append(Finding("ERROR" if ph.group(0).startswith("Error!") else "WARN", name, "placeholder",
                             f"\"{ph.group(0)}\" in: \"{p.text[:90]}\""))

    for (kind, num), titles in captions.items():
        if len(titles) > 1:
            f.append(Finding("ERROR", name, "caption-duplicate",
                             f"{kind} {num} is used {len(titles)} times: " + " | ".join(t[:50] for t in titles)))
    for kind, seq in order.items():
        for (a, an), (b, bn) in zip(seq, seq[1:]):
            if b < a:
                f.append(Finding("WARN", name, "caption-order", f"{kind} {bn} comes after {kind} {an}."))
        if len(separators[kind]) > 1:
            f.append(Finding("INFO", name, "caption-style",
                             f"{kind} captions mix separators: {' '.join(sorted(separators[kind]))}"))
    caption_nums = set(captions)
    for kind, num in sorted(mentions - caption_nums, key=lambda x: (x[0], num_key(x[1]))):
        # "Figure 3" may legitimately refer to the "Figure 3.x" group.
        if not any(k == kind and (c == num or c.startswith(num + ".")) for k, c in caption_nums):
            f.append(Finding("ERROR", name, "caption-reference", f"Text mentions {kind} {num}, but no such caption exists."))
    if strict:
        for kind, num in sorted(caption_nums - mentions, key=lambda x: (x[0], num_key(x[1]))):
            f.append(Finding("INFO", name, "caption-unreferenced", f"{kind} {num} is never mentioned in the text."))
    f += [Finding(lvl, name, check, msg) for lvl, check, msg in check_standards(path.stem, doc)]
    stats = {"paragraphs": len(paras), "figures": sum(1 for k in captions if k[0] == "Figure"),
             "tables": sum(1 for k in captions if k[0] == "Table")}
    return f, {"captions": captions, "stats": stats}


def check_xlsx(path: Path) -> list[Finding]:
    f = []
    with zipfile.ZipFile(path) as z:
        shared = z.read("xl/sharedStrings.xml").decode("utf-8") if "xl/sharedStrings.xml" in z.namelist() else ""
        for part in sorted(n for n in z.namelist() if re.fullmatch(r"xl/worksheets/sheet\d+\.xml", n)):
            xml = z.read(part).decode("utf-8")
            for ref, val in re.findall(r'<c r="([A-Z]+\d+)"[^>]*t="e"[^>]*>.*?<v>([^<]*)</v>', xml, re.S):
                f.append(Finding("ERROR", path.name, "cell-error", f"{part.split('/')[-1]} {ref}: {val}"))
    for ph in set(PLACEHOLDER_RE.findall(shared)):
        token = next(t for t in ph if t)
        f.append(Finding("WARN", path.name, "placeholder", f"\"{token}\" appears in a cell."))
    return f


def drawio_pages(path: Path) -> list[str]:
    xml = path.read_text(encoding="utf-8", errors="replace")
    return [re.sub(r"&amp;", "&", n) for n in re.findall(r'<diagram [^>]*name="([^"]*)"', xml)]


def check_diagram_sync(diagram: Path, report: Path, captions: dict) -> list[Finding]:
    f = []
    for page in drawio_pages(diagram):
        m = CAPTION_RE.match(page.strip())
        if not m:
            continue
        kind, num, title = m.group(1), m.group(2), m.group(4)
        doc_titles = captions.get((kind, num))
        if not doc_titles:
            f.append(Finding("WARN", diagram.name, "diagram-sync", f"Tab \"{kind} {num}\" has no caption in {report.name}."))
        elif norm(title) not in {norm(t) for t in doc_titles}:
            f.append(Finding("WARN", diagram.name, "diagram-sync",
                             f"{kind} {num} title differs: tab \"{title[:60]}\" vs report \"{doc_titles[0][:60]}\""))
    return f


def check_drawio(path: Path, verbose: bool) -> list[Finding]:
    node = shutil.which("node")
    if not node:
        return [Finding("WARN", path.name, "drawio", "Node.js not found; draw.io validation skipped.")]
    cmd = [node, str(DRAWIO_SCRIPT), "check", str(path), "--json"] + (["--verbose"] if verbose else [])
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    try:
        data = json.loads(r.stdout)
    except json.JSONDecodeError:
        return [Finding("ERROR", path.name, "drawio", (r.stderr or r.stdout).strip()[:300])]
    out = [Finding("ERROR", path.name, "drawio", e) for e in data.get("errors", [])]
    for page in data.get("pages", []):
        out += [Finding("ERROR", path.name, "drawio", e) for e in page.get("errors", [])]
        out += [Finding("WARN", path.name, "drawio-layout", w) for w in page.get("warnings", [])]
    if r.returncode and not out:
        out.append(Finding("ERROR", path.name, "drawio", "draw.io check failed; run tools/drawio/drawio.mjs check for details."))
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--no-drawio", action="store_true", help="skip the Node.js draw.io validation")
    ap.add_argument("--drawio-verbose", action="store_true",
                    help="also report draw.io overlaps and edges crossing unrelated shapes")
    ap.add_argument("--strict", action="store_true", help="also report captions never mentioned in the text")
    ap.add_argument("--json", action="store_true", help="print findings as JSON")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    findings: list[Finding] = []
    summary = {}
    captions_by_report = {}
    for path in sorted(REPORT_DIR.glob("*.docx")):
        if path.name.startswith("~$"):
            continue
        res, info = check_docx(path, args.strict)
        findings += res
        captions_by_report[path.name] = info["captions"]
        summary[path.name] = info["stats"]
    for path in sorted(REPORT_DIR.glob("*.xlsx")):
        if not path.name.startswith("~$"):
            findings += check_xlsx(path)
    for diagram in sorted(p for p in DIAGRAM_DIR.iterdir() if p.is_file()):
        if not args.no_drawio:
            findings += check_drawio(diagram, args.drawio_verbose)
        report = DIAGRAM_SYNC.get(diagram.stem if diagram.suffix == ".drawio" else diagram.name)
        if report and report in captions_by_report:
            findings += check_diagram_sync(diagram, REPORT_DIR / report, captions_by_report[report])

    if args.json:
        print(json.dumps({"summary": summary, "findings": [asdict(x) for x in findings]}, ensure_ascii=False, indent=2))
    else:
        for name, s in summary.items():
            print(f"{name}: {s['figures']} figures, {s['tables']} tables, {s['paragraphs']} paragraphs")
        print()
        for x in sorted(findings, key=lambda x: (x.file, ["ERROR", "WARN", "INFO"].index(x.level), x.check)):
            print(f"{x.level:5} {x.file} [{x.check}] {x.message}")
        counts = {lvl: sum(1 for x in findings if x.level == lvl) for lvl in ("ERROR", "WARN", "INFO")}
        print(f"\n{counts['ERROR']} errors, {counts['WARN']} warnings, {counts['INFO']} info")
    return 1 if any(x.level == "ERROR" for x in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
