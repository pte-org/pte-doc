"""Geometry check for a generated class-diagram file: edge segments vs boxes, overlapping segments, label clashes.

    python -I tools/class_diagram/verify.py [Diagram-generated/class-diagrams.drawio]
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

DEFAULT = Path(__file__).resolve().parent.parent.parent / "Diagram-generated" / "class-diagrams.drawio"


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT
    xml = path.read_text(encoding="utf-8")
    problems = 0
    for name, body in re.findall(r'<diagram [^>]*name="([^"]*)"[^>]*>(.*?)</diagram>', xml, re.S):
        boxes = {m[0]: tuple(map(float, m[1:])) for m in re.findall(
            r'<mxCell id="(c\d+)"[^>]*vertex="1"[^>]*><mxGeometry x="([\d.-]+)" y="([\d.-]+)" width="([\d.]+)" '
            r'height="([\d.]+)"', body)}
        segs = []
        for eid, style, src, dst, pts in re.findall(
                r'<mxCell id="(e\d+)" value="" style="([^"]*)" edge="1" parent="1" source="(\w+)" target="(\w+)">'
                r'<mxGeometry relative="1" as="geometry"><Array as="points">(.*?)</Array>', body):
            s, t = boxes[src], boxes[dst]
            ex, ey = (float(re.search(k + r"=([\d.]+)", style).group(1)) for k in ("exitX", "exitY"))
            nx, ny = (float(re.search(k + r"=([\d.]+)", style).group(1)) for k in ("entryX", "entryY"))
            p = [(s[0] + ex * s[2], s[1] + ey * s[3])]
            p += [tuple(map(float, xy)) for xy in re.findall(r'x="([\d.-]+)" y="([\d.-]+)"', pts)]
            p += [(t[0] + nx * t[2], t[1] + ny * t[3])]
            for a, b in zip(p, p[1:]):
                if abs(a[0] - b[0]) > 0.5 and abs(a[1] - b[1]) > 0.5:
                    print(f"WARN {name[:40]}: {eid} has a diagonal segment {a}->{b}")
                    problems += 1
                segs.append((eid, a, b))
                for cid, (x, y, w, h) in boxes.items():
                    if _crosses(a, b, x + 1, y + 1, w - 2, h - 2):
                        print(f"ERROR {name[:40]}: {eid} crosses box {cid}")
                        problems += 1
        paths = {}
        for eid, a, b in segs:
            paths.setdefault(eid, [a]).append(b)
        rects = []
        for lid, text, rx, oy in re.findall(
                r'<mxCell id="(e\d+(?:role|mult))" value="([^"]*)"[^>]*><mxGeometry x="([\d.-]+)" y="([\d.-]+)"', body):
            pts = paths[re.match(r"e\d+", lid).group(0)]
            cx, cy, vertical = _point_at(pts, float(rx))
            w, h = len(html.unescape(text)) * 6.6 + 4, 16
            cx, cy = (cx + float(oy), cy) if vertical else (cx, cy + float(oy))
            rects.append((lid, cx - w / 2, cy - h / 2, w, h))
        for i, (l1, x1, y1, w1, h1) in enumerate(rects):
            for l2, x2, y2, w2, h2 in rects[i + 1:]:
                if x1 < x2 + w2 and x2 < x1 + w1 and y1 < y2 + h2 and y2 < y1 + h1:
                    print(f"ERROR {name[:40]}: labels {l1} and {l2} overlap")
                    problems += 1
            for cid, (x, y, w, h) in boxes.items():
                if x1 < x + w and x < x1 + w1 and y1 < y + h and y < y1 + h1:
                    print(f"ERROR {name[:40]}: label {l1} covers box {cid}")
                    problems += 1
        for i, (e1, a1, b1) in enumerate(segs):
            for e2, a2, b2 in segs[i + 1:]:
                if e1 != e2 and _overlap(a1, b1, a2, b2):
                    print(f"ERROR {name[:40]}: {e1} and {e2} run on top of each other near {a1}")
                    problems += 1
    print("geometry ok" if not problems else f"{problems} geometry problems")
    return 1 if problems else 0


def _point_at(pts, rel: float):
    """Point at relative position rel (-1..1) along a polyline, and whether that segment is vertical."""
    lengths = [abs(b[0] - a[0]) + abs(b[1] - a[1]) for a, b in zip(pts, pts[1:])]
    dist = (rel + 1) / 2 * sum(lengths)
    for (a, b), n in zip(zip(pts, pts[1:]), lengths):
        if dist <= n and n:
            t = dist / n
            return a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]), abs(a[0] - b[0]) < 0.5
        dist -= n
    return pts[-1][0], pts[-1][1], True


def _crosses(a, b, x, y, w, h) -> bool:
    (x1, y1), (x2, y2) = a, b
    if abs(x1 - x2) < 0.5:
        return x < x1 < x + w and max(min(y1, y2), y) < min(max(y1, y2), y + h)
    if abs(y1 - y2) < 0.5:
        return y < y1 < y + h and max(min(x1, x2), x) < min(max(x1, x2), x + w)
    return False


def _overlap(a1, b1, a2, b2) -> bool:
    same = lambda *v: max(v) - min(v) < 0.5
    if same(a1[0], b1[0], a2[0], b2[0]):
        lo1, hi1 = sorted((a1[1], b1[1])); lo2, hi2 = sorted((a2[1], b2[1]))
        return min(hi1, hi2) - max(lo1, lo2) > 1
    if same(a1[1], b1[1], a2[1], b2[1]):
        lo1, hi1 = sorted((a1[0], b1[0])); lo2, hi2 = sorted((a2[0], b2[0]))
        return min(hi1, hi2) - max(lo1, lo2) > 1
    return False


if __name__ == "__main__":
    sys.exit(main())
