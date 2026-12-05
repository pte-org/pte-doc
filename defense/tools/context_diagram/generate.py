"""Generate the Report 3 context diagram (DFD level 0) from spec.json, in the SmartDroneInspection style.

    python -I tools/context_diagram/generate.py

Entities stand in two columns, the system is one circle in the middle. Each data flow leaves its own port on
the entity box horizontally. A flow level with the circle runs straight into it; a flow above (below) the
circle bends once into its own vertical lane and enters the top (bottom) of the circle. The higher a flow
above the circle, the closer to the centre its lane, so no vertical lane cuts another flow's horizontal
segment. The radius grows until every flow has a lane. The script then checks that no two segments cross,
no segment enters a box and every label fits on its horizontal segment.
Output: Diagram-generated/context-diagram.drawio (tab id and name of the Report 3 tab).
"""
from __future__ import annotations

import html
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUTPUT = HERE.parent.parent / "Diagram-generated" / "context-diagram.drawio"

STEP = 24           # distance between two ports of one box
BOX_PAD = 14
BOX_GAP = 24
BOX_W = 240
LANE = 14           # distance between two vertical lanes
BAND = 0.70         # flows within BAND * r of the centre run straight in
LANE_SPAN = 0.704   # lanes stay inside the half-chord at BAND (0.714 r), so they never cut a straight flow
CHAR_PX = 6.0       # Helvetica 11 average glyph width
TOP = 40
SHAPES = {
    "system": "ellipse;whiteSpace=wrap;html=1;aspect=fixed;strokeWidth=1.5;fontStyle=1;fontSize=17;"
              "fontFamily=Helvetica;align=center;",
    "person": "rounded=0;whiteSpace=wrap;html=1;strokeWidth=1.5;fontStyle=1;fontSize=14;fontFamily=Helvetica;"
              "align=center;",
    "service": "rounded=0;whiteSpace=wrap;html=1;strokeWidth=1.5;fontStyle=1;fontSize=14;fontFamily=Helvetica;"
               "align=center;",
}
STYLES = {
    "edge": "edgeStyle=none;rounded=0;html=1;strokeColor=#000000;strokeWidth=1.1;endArrow=classic;endFill=1;"
            "fontSize=11;fontColor=#000000;fontFamily=Helvetica;labelBackgroundColor=#FFFFFF;"
            "exitPerimeter=0;entryPerimeter=0;",
}


def column(entities: list[dict]) -> tuple[list[dict], float]:
    y, boxes = 0.0, []
    for ent in entities:
        flows = [("in", t) for t in ent.get("in", [])] + [("out", t) for t in ent.get("out", [])]
        h = 2 * BOX_PAD + STEP * (len(flows) - 1) + 20
        first = y + (h - STEP * (len(flows) - 1)) / 2
        boxes.append({**ent, "y": y, "h": h,
                      "ports": [(d, t, first + i * STEP) for i, (d, t) in enumerate(flows)]})
        y += h + BOX_GAP
    return boxes, y - BOX_GAP


def lanes(ys: list[float], cy: float, r: float) -> dict[float, float] | None:
    """Lane distance from the centre for every bent flow, or None when they do not fit.

    Flows are taken from the outside in (top first above the circle, bottom first below). Each lane is at
    least LANE beyond the previous one and outside the circle at the flow's own height, so the horizontal
    part stops before the outline.
    """
    out = {}
    for group in (sorted(y for y in ys if y < cy - BAND * r),
                  sorted((y for y in ys if y > cy + BAND * r), reverse=True)):
        dist = 14 - LANE
        for y in group:
            half_chord = math.sqrt(max(0.0, r * r - (y - cy) ** 2))
            dist = max(dist + LANE, half_chord + 12)
            if dist > LANE_SPAN * r:
                return None
            out[y] = dist
    return out


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    spec = json.loads((HERE / "spec.json").read_text(encoding="utf-8"))
    for kind, shape in SHAPES.items():       # colours come from spec["palette"]
        c = spec["palette"][kind]
        STYLES[kind] = shape + f"fillColor={c['fill']};strokeColor={c['stroke']};fontColor={c['font']};"
    sides = {}
    for side in ("left", "right"):
        sides[side] = column(spec[side])
    height = max(h for _, h in sides.values())
    cy = TOP + height / 2
    for side, (boxes, h) in sides.items():
        for b in boxes:
            b["abs_y"] = TOP + (height - h) / 2 + b["y"]
            b["ports"] = [(d, t, TOP + (height - h) / 2 + y) for d, t, y in b["ports"]]
    port_ys = {s: [y for b in bs for _, _, y in b["ports"]] for s, (bs, _) in sides.items()}
    r = next(r for r in range(200, 3000, 5) if all(lanes(ys, cy, r) is not None for ys in port_ys.values()))
    longest = max(len(t) for bs, _ in sides.values() for b in bs for _, t, _ in b["ports"])
    gap = longest * CHAR_PX + 60
    cx = 40 + BOX_W + gap + r
    box_x = {"left": 40, "right": cx + r + gap}

    q = lambda s: html.escape(s, quote=True)
    cells = ['<mxCell id="0" />', '<mxCell id="1" parent="0" />',
             f'<mxCell id="proc" value="{q(spec["system"])}" style="{STYLES["system"]}" vertex="1" parent="1">'
             f'<mxGeometry x="{cx - r:.0f}" y="{cy - r:.0f}" width="{2 * r}" height="{2 * r}" as="geometry" />'
             '</mxCell>']
    segments, rects, problems, n = [], [], [], 0
    for side, (boxes, _) in sides.items():
        sign = -1 if side == "left" else 1
        edge_x = box_x[side] + (BOX_W if side == "left" else 0)
        flows = [(y, d, t, i) for i, b in enumerate(boxes) for d, t, y in b["ports"]]
        lane_x = {y: cx + sign * d for y, d in lanes(port_ys[side], cy, r).items()}
        for i, b in enumerate(boxes):
            bid = f"{side[0]}{i}"
            rects.append((box_x[side], b["abs_y"], BOX_W, b["h"]))
            cells.append(f'<mxCell id="{bid}" value="{q(b["name"].replace(chr(10), "<br>"))}" '
                         f'style="{STYLES[b["kind"]]}" vertex="1" parent="1"><mxGeometry x="{box_x[side]}" '
                         f'y="{b["abs_y"]:.0f}" width="{BOX_W}" height="{b["h"]:.0f}" as="geometry" /></mxCell>')
        for f in flows:
            y, direction, text, i = f
            bid = f"{side[0]}{i}"
            if y in lane_x:
                lx = lane_x[y]
                ey = cy + (-1 if y < cy else 1) * math.sqrt(r * r - (lx - cx) ** 2)
                path = [(edge_x, y), (lx, y), (lx, ey)]
            else:
                path = [(edge_x, y), (cx + sign * math.sqrt(r * r - (y - cy) ** 2), y)]
            horizontal = abs(path[1][0] - path[0][0])
            if len(text) * CHAR_PX + 20 > horizontal:
                problems.append(f"label does not fit its arrow: {text}")
            label_mid = (path[0][0] + path[1][0]) / 2
            segments += [(n, a, c) for a, c in zip(path, path[1:])]
            rects.append((label_mid - len(text) * CHAR_PX / 2, y - 17, len(text) * CHAR_PX, 14))
            inbound = direction == "in"
            pts = path if inbound else list(reversed(path))
            by, bh = boxes[i]["abs_y"], boxes[i]["h"]
            box_port = (1.0 if side == "left" else 0.0, (y - by) / bh)
            end = path[-1]
            circle_port = ((end[0] - (cx - r)) / (2 * r), (end[1] - (cy - r)) / (2 * r))
            src, dst = (bid, "proc") if inbound else ("proc", bid)
            (sx, sy), (tx, ty) = (box_port, circle_port) if inbound else (circle_port, box_port)
            style = STYLES["edge"] + f"exitX={sx:.6f};exitY={sy:.6f};entryX={tx:.6f};entryY={ty:.6f};"
            waypoints = "".join(f'<mxPoint x="{px:.1f}" y="{py:.1f}" />' for px, py in pts[1:-1])
            lengths = [abs(b[0] - a[0]) + abs(b[1] - a[1]) for a, b in zip(pts, pts[1:])]
            h_index = 0 if inbound else len(lengths) - 1
            rel = 2 * (sum(lengths[:h_index]) + lengths[h_index] / 2) / sum(lengths) - 1
            cells.append(f'<mxCell id="f{n}" value="{q(text)}" style="{style}" edge="1" parent="1" source="{src}" '
                         f'target="{dst}"><mxGeometry x="{rel:.4f}" relative="1" as="geometry">'
                         f'<mxPoint as="offset" x="0" y="-10" /><Array as="points">{waypoints}</Array>'
                         '</mxGeometry></mxCell>')
            n += 1
    problems += check(segments, rects)
    for f, a, b in segments:                   # no segment may run inside the circle
        t = max(0.0, min(1.0, ((cx - a[0]) * (b[0] - a[0]) + (cy - a[1]) * (b[1] - a[1]))
                         / max(1e-9, (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2)))
        px, py = a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])
        if math.hypot(px - cx, py - cy) < r - 1:
            problems.append(f"flow f{f} runs inside the circle near ({px:.0f}, {py:.0f})")
    model = ('<mxGraphModel dx="1600" dy="1000" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" '
             'arrows="1" fold="1" page="0" pageScale="1" math="0" shadow="0" background="#FFFFFF"><root>'
             + "".join(cells) + "</root></mxGraphModel>")
    tab = f'<diagram id="{q(spec["tab_id"])}" name="{q(spec["figure"])}">{model}</diagram>'
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(f'<mxfile host="app.diagrams.net" pages="1">\n  {tab}\n</mxfile>\n', encoding="utf-8",
                      newline="\n")
    people = sum(b["kind"] == "person" for bs, _ in sides.values() for b in bs)
    print(f"{people} people, {sum(len(bs) for bs, _ in sides.values()) - people} external services, {n} data flows; "
          f"circle r={r}; canvas {box_x['right'] + BOX_W + 40:.0f} x {height + 2 * TOP:.0f}")
    for p in problems:
        print("ERROR", p)
    print("geometry ok" if not problems else f"{len(problems)} problems")
    return 1 if problems else 0


def check(segments: list, rects: list) -> list[str]:
    """Orthogonal segments of different flows must not cross; no segment may enter a box or a label."""
    out = []
    for i, (f1, a1, b1) in enumerate(segments):
        for f2, a2, b2 in segments[i + 1:]:
            if f1 != f2 and _intersects(a1, b1, a2, b2):
                out.append(f"flows f{f1} and f{f2} cross near ({a1[0]:.0f}, {a1[1]:.0f})")
    for f, a, b in segments:
        for x, y, w, h in rects:
            if _through(a, b, x + 2, y + 2, w - 4, h - 4):
                out.append(f"flow f{f} passes through a box or label at ({x:.0f}, {y:.0f})")
                break
    return out


def _intersects(a1, b1, a2, b2) -> bool:
    h1, h2 = abs(a1[1] - b1[1]) < 0.5, abs(a2[1] - b2[1]) < 0.5
    if h1 == h2:                                   # parallel: overlap only if collinear
        k = 1 if h1 else 0
        if abs(a1[k] - a2[k]) > 0.5:
            return False
        j = 1 - k
        lo1, hi1 = sorted((a1[j], b1[j])); lo2, hi2 = sorted((a2[j], b2[j]))
        return min(hi1, hi2) - max(lo1, lo2) > 0.5
    hs, vs = ((a1, b1), (a2, b2)) if h1 else ((a2, b2), (a1, b1))
    (hx1, hy), (hx2, _) = hs
    (vx, vy1), (_, vy2) = vs
    return min(hx1, hx2) + 0.5 < vx < max(hx1, hx2) - 0.5 and min(vy1, vy2) + 0.5 < hy < max(vy1, vy2) - 0.5


def _through(a, b, x, y, w, h) -> bool:
    if abs(a[1] - b[1]) < 0.5:
        return y < a[1] < y + h and max(min(a[0], b[0]), x) < min(max(a[0], b[0]), x + w)
    return x < a[0] < x + w and max(min(a[1], b[1]), y) < min(max(a[1], b[1]), y + h)


if __name__ == "__main__":
    sys.exit(main())
