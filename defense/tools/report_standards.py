"""Writing-standard checks for one .docx report: Record of Changes, business prose and role names.

Used by check_reports.py; returns (level, check, message) tuples.
"""
from __future__ import annotations

import re
from collections import Counter
from datetime import date

# Roles are proper nouns in every report ("the Host", "a Student").
ROLES = ("Student", "Host", "Examiner", "Proctor")
ROLE_RE = re.compile(r"\b(" + "|".join(r.lower() for r in ROLES) + r")(s?)\b")
# Reports written for business readers: no internal enum names in the prose.
BUSINESS_REPORTS = ("Report 1", "Report 2", "Report 3")
SNAKE_ENUM_RE = re.compile(r"\b[A-Z]{2,}_[A-Z0-9_]+\b")
ARROW_RE = re.compile(r"(?<![<-])->(?!>)")
ROC_ACTIONS = {"A", "M", "D"}


def _text(xml: str) -> str:
    return "".join(re.findall(r"<w:t(?:\s[^>]*)?>([^<]*)</w:t>", xml)).replace("&amp;", "&").strip()


def _rows(table_xml: str) -> list[list[str]]:
    return [[_text(c) for c in re.findall(r"<w:tc>.*?</w:tc>", r, re.S)]
            for r in re.findall(r"<w:tr[ >].*?</w:tr>", table_xml, re.S)]


def _is_toc(p: str) -> bool:
    return "PAGEREF" in p or 'w:anchor="_Toc' in p or ("<w:hyperlink w:anchor=" in p and "<w:tab/>" in p)         or bool(re.search(r'<w:pStyle w:val="(TOC|TableofFigures)', p))


def _parse_date(s: str) -> date | None:
    for pat, order in ((r"(\d{4})-(\d{1,2})-(\d{1,2})", "ymd"), (r"(\d{1,2})/(\d{1,2})/(\d{4})", "dmy")):
        m = re.fullmatch(pat, s.strip())
        if m:
            parts = dict(zip(order, map(int, m.groups())))
            try:
                return date(parts["y"], parts["m"], parts["d"])
            except ValueError:
                return None
    return None


def check_record_of_changes(doc: str) -> list[tuple[str, str, str]]:
    tables = re.findall(r"<w:tbl>.*?</w:tbl>", doc, re.S)
    roc = next((rows for rows in map(_rows, tables)
                if rows and any("change" in c.lower() and "description" in c.lower() for c in rows[0])
                and any("charge" in c.lower() for c in rows[0])), None)
    if roc is None:
        return [("ERROR", "record-of-changes", "No Record of Changes table (header with \"In charge\" and \"Change Description\").")]
    out = []
    entries = [r for r in roc[1:] if any(r)]
    if not entries:
        out.append(("WARN", "record-of-changes", "The Record of Changes table has no entry."))
    formats, people, dates = set(), Counter(), []
    for row in entries:
        cells = (row + ["", "", "", ""])[:4]
        when, action, who, what = cells
        d = _parse_date(when)
        if d is None:
            out.append(("WARN", "record-of-changes", f"Unreadable date \"{when}\" in the row \"{what[:50]}\"."))
        else:
            formats.add("YYYY-MM-DD" if "-" in when else "DD/MM/YYYY")
            dates.append((d, when))
        if action.strip().upper() not in ROC_ACTIONS:
            out.append(("WARN", "record-of-changes", f"Action \"{action}\" is not A, M or D (row dated {when})."))
        if not who.strip() or not what.strip():
            out.append(("WARN", "record-of-changes", f"Row dated {when} has an empty \"In charge\" or description."))
        people[who.strip()] += 1
    for (a, aw), (b, bw) in zip(dates, dates[1:]):
        if b < a:
            out.append(("WARN", "record-of-changes", f"Date {bw} comes after {aw}; rows are not in date order."))
    if len(formats) > 1:
        out.append(("INFO", "record-of-changes", "Dates mix formats: " + ", ".join(sorted(formats))))
    out.append(("INFO", "record-of-changes", f"{len(entries)} entries; in charge: "
                + ", ".join(f"{p} ×{n}" for p, n in people.most_common())))
    return out


def check_prose(report: str, doc: str) -> list[tuple[str, str, str]]:
    """Paragraphs outside tables only: tables legitimately hold codes, enums and lowercase identifiers."""
    prose = re.sub(r"<w:tbl>.*?</w:tbl>", "", doc, flags=re.S)
    paras = [t for t in (_text(p) for p in re.findall(r"<w:p[ >].*?</w:p>", prose, re.S) if not _is_toc(p)) if t]
    out = []

    arrows = [p for p in paras if ARROW_RE.search(p)]
    if arrows:
        out.append(("WARN", "prose-arrow", f"{len(arrows)} paragraphs use \"->\"; write the step in words or use →. "
                    f"First: \"{arrows[0][:80]}\""))

    if report.startswith(BUSINESS_REPORTS):
        enums = Counter(e for p in paras for e in SNAKE_ENUM_RE.findall(p))
        if enums:
            out.append(("WARN", "prose-enum", "Internal names in business prose: "
                        + ", ".join(f"{e} ×{n}" if n > 1 else e for e, n in enums.most_common(8))))

    lower: Counter = Counter()
    example = {}
    for p in paras:
        for m in ROLE_RE.finditer(p):
            before = p[:m.start()].rstrip()
            # Sentence starts are capitalised anyway; hyphenated compounds are not role names.
            if not before or before.endswith((".", ":", "!", "?")) or p[m.end():m.end() + 1] == "-"                     or before.lower().endswith(("virtual", "local", "docker")):
                continue
            word = m.group(0)
            lower[word] += 1
            example.setdefault(word, p[max(0, m.start() - 40):m.end() + 40])
    if lower:
        detail = "; ".join(f"{w} ×{n} (\"…{example[w]}…\")" for w, n in lower.most_common(4))
        out.append(("INFO", "role-name", f"{sum(lower.values())} role names in lower case "
                    f"(write {', '.join(ROLES)}): {detail}"))
    return out


def check_standards(report: str, doc: str) -> list[tuple[str, str, str]]:
    return check_record_of_changes(doc) + check_prose(report, doc)
