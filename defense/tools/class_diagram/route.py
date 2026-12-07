"""Layered layout and explicit orthogonal routing for generated class diagrams.

Every edge leaves the bottom of the upper box through its own port, runs on its own horizontal lane in the
gap below that row, drops through a free corridor when it skips rows, and enters the top of the lower box
through its own port. Lanes and ports are never shared, so no two edges overlap and no edge crosses a box.
Edges between boxes of one row loop through the gap below the row (bottom to bottom).
"""
from __future__ import annotations

LANE = 24          # vertical distance between lanes in a gap
GAP_PAD = 34       # free space above the first and below the last lane of a gap
CORRIDOR_STEP = 16
MARGIN = 40        # frame padding, also the outer corridor
MIN_GAP = 110      # vertical space between rows, enough for a label on a straight edge
PORT_PAD = 30      # keep ports away from box corners
PORT_SPACING = 28  # minimum distance between two ports on one side


def place(boxes: list[dict], edges: list[dict], row_of: dict[str, int], gap_x: int) -> tuple:
    by_name = {b["name"]: b for b in boxes}
    order = sorted(set(row_of.values()))
    rank = {r: i for i, r in enumerate(order)}
    rows: list[list[dict]] = [[] for _ in order]
    for b in boxes:
        b["row"] = rank[row_of[b["name"]]]
        rows[b["row"]].append(b)

    neighbours = {b["name"]: set() for b in boxes}
    for e in edges:
        neighbours[e["src"]].add(e["dst"])
        neighbours[e["dst"]].add(e["src"])

    # Start packed and centred, then pull every box towards the boxes it is linked to (rows above on the way
    # down, rows below on the way up) so linked boxes stand above each other and their edges can run straight.
    widths = [sum(b["w"] for b in r) + gap_x * (len(r) - 1) for r in rows]
    full = max(widths)
    for i, row in enumerate(rows):
        x = MARGIN + (full - widths[i]) / 2
        for b in row:
            b["x"], b["cx"] = x, x + b["w"] / 2
            x += b["w"] + gap_x
    passes = [(True, range(1, len(rows))), (False, range(len(rows) - 2, -1, -1))] * 3
    for down, sweep in passes:
        for i in sweep:
            row = rows[i]
            def wanted(b, i=i, down=down):
                xs = [by_name[n]["cx"] for n in neighbours[b["name"]]
                      if (by_name[n]["row"] < i if down else by_name[n]["row"] > i)]
                return sum(xs) / len(xs) if xs else b["cx"]
            target = {b["name"]: wanted(b) for b in row}
            key = {}
            for b in sorted(row, key=lambda b: 1 if b.get("chain_parent") else 0):
                parent = b.get("chain_parent")
                key[b["name"]] = key[parent] + 1e-3 if parent in key else target[b["name"]]
            row.sort(key=lambda b: key[b["name"]])
            _spread(row, target, gap_x)
    left = min(b["x"] for b in boxes)
    for b in boxes:                            # shift everything so the leftmost box starts at the margin
        b["x"] = round(b["x"] - left + MARGIN)
        b["cx"] = b["x"] + b["w"] / 2
    full = max(b["x"] + b["w"] for b in boxes) - MARGIN

    # Which gap each edge uses: gap g lies below row g.
    for e in edges:
        a, b = by_name[e["src"]], by_name[e["dst"]]
        e["flip"] = a["row"] > b["row"]
        up, low = (b, a) if e["flip"] else (a, b)
        e["up"], e["low"] = up, low
        e["same"] = up["row"] == low["row"]
        if e["same"]:
            row = rows[a["row"]]
            ia, ib = row.index(a), row.index(b)
            e["side"] = abs(ia - ib) == 1
        e["gaps"] = [up["row"]] if e["same"] or low["row"] == up["row"] + 1 else [up["row"], low["row"] - 1]

    corridors = _corridors(rows, full)
    used_corridor: dict[int, int] = {}
    for e in edges:                            # far x for port ordering and corridor choice
        if e.get("side"):
            continue
        up, low = e["up"], e["low"]
        if len(e["gaps"]) == 2:
            span = range(up["row"] + 1, low["row"])
            free = _intersect([corridors[r] for r in span])
            # Prefer a corridor between the two boxes (the edge then never turns back); otherwise the one
            # nearest the target box, so the edge drops beside its target instead of crossing the middle.
            a_, b_ = sorted((up["cx"], low["cx"]))
            def dist(iv, t):
                return 0 if iv[0] <= t <= iv[1] else min(abs(t - iv[0]), abs(t - iv[1]))

            def cost(iv, a_=a_, b_=b_, t=low["cx"], u=up["cx"]):
                between = 0 if iv[1] >= a_ and iv[0] <= b_ else 1
                return (between, dist(iv, t) + dist(iv, u))
            lo, hi = min(free, key=cost)
            target = min(max(low["cx"], lo), hi)
            key = (lo, hi)
            n = used_corridor.get(hash(key), 0)
            used_corridor[hash(key)] = n + 1
            mid = min(max(target, lo + CORRIDOR_STEP), hi - CORRIDOR_STEP)
            offset = (n + 1) // 2 * (1 if n % 2 else -1)       # 0, +1, -1, +2, -2 ... steps
            e["corridor"] = mid + offset * CORRIDOR_STEP

    # Straight edges: adjacent rows whose boxes overlap horizontally get one vertical segment.
    used: dict[tuple, list] = {}
    for e in sorted(edges, key=lambda e: abs(e["up"]["cx"] - e["low"]["cx"])):
        up, low = e["up"], e["low"]
        if e.get("side") or e["same"] or len(e["gaps"]) != 1 or low["row"] != up["row"] + 1:
            continue
        lo = max(up["x"], low["x"]) + PORT_PAD
        hi = min(up["x"] + up["w"], low["x"] + low["w"]) - PORT_PAD
        if hi < lo:
            continue
        sides = [(up["name"], "bottom"), (low["name"], "top")]
        mid = (lo + hi) / 2
        for step in range(0, int(hi - lo) + 1, 4):
            for px in (mid - step / 2, mid + step / 2):
                if lo <= px <= hi and all(abs(px - q) >= PORT_SPACING for side in sides for q in used.get(side, [])):
                    break
            else:
                continue
            break
        else:
            continue
        px = round(px)
        for side in sides:
            used.setdefault(side, []).append(px)
        e["straight"] = px

    # Ports: bottom of the upper box, top of the lower box (bottom for same-row loops).
    sides: dict[tuple, list] = {}
    for e in edges:
        if e.get("side"):
            continue
        if "straight" in e:
            for end, box, fy in (("start", e["up"], 1), ("end", e["low"], 0)):
                e[end + "_px"] = e["straight"]
                e[end + "_fx"] = (e["straight"] - box["x"]) / box["w"]
                e[end + "_fy"] = fy
            continue
        first_far = e.get("corridor", e["low"]["cx"])
        last_far = e.get("corridor", e["up"]["cx"])
        sides.setdefault((e["up"]["name"], "bottom"), []).append((first_far, e, "start"))
        sides.setdefault((e["low"]["name"], "bottom" if e["same"] else "top"), []).append((last_far, e, "end"))
    for (name, side), items in sides.items():
        items.sort(key=lambda t: t[0])
        box = by_name[name]
        taken = used.get((name, side), [])
        slots = [round(box["x"] + k / 40 * box["w"]) for k in range(2, 39)]
        slots = [x for x in slots if all(abs(x - q) >= PORT_SPACING for q in taken)]
        picks = [slots[round(i * (len(slots) - 1) / max(1, len(items) - 1))] if len(items) > 1
                 else min(slots, key=lambda x: abs(x - items[0][0])) for i in range(len(items))]
        for px, (_, e, end) in zip(sorted(set(picks)) if len(set(picks)) == len(picks) else picks, items):
            e[end + "_px"] = px
            e[end + "_fx"] = (px - box["x"]) / box["w"]
            e[end + "_fy"] = 1 if side == "bottom" else 0

    # Lanes per gap, then row y positions from the lane counts.
    lanes: dict[int, list] = {}
    for e in edges:
        if "straight" in e or e.get("side"):
            continue
        for k, g in enumerate(e["gaps"]):
            lanes.setdefault(g, []).append((e, k))
    for g in lanes:
        lanes[g].sort(key=lambda t: min(t[0]["start_px"], t[0]["end_px"]))
    y = 60
    row_top, gap_top = [], []
    for i, row in enumerate(rows):
        row_top.append(y)
        bottom = y + max(b["h"] for b in row)
        gap_top.append(bottom)
        y = bottom + max(MIN_GAP, 2 * GAP_PAD + LANE * max(0, len(lanes.get(i, [])) - 1))
    for b in boxes:
        b["y"] = row_top[b["row"]]
    lane_y = {}
    for g, items in lanes.items():
        for k, (e, which) in enumerate(items):
            lane_y[(id(e), which)] = gap_top[g] + GAP_PAD + k * LANE

    for e in edges:
        if e.get("side"):
            a, b = by_name[e["src"]], by_name[e["dst"]]
            y0 = round(max(a["y"], b["y"]) + min(a["h"], b["h"]) / 2)
            left, right = (a, b) if a["x"] < b["x"] else (b, a)
            path = [(left["x"] + left["w"], y0), (right["x"], y0)]
            fa = ((1 if a is left else 0), (y0 - a["y"]) / a["h"])
            fb = ((1 if b is left else 0), (y0 - b["y"]) / b["h"])
            if a is not left:
                path.reverse()
            e["exit"], e["entry"] = fa, fb
            e["points"] = []
            e["path"] = path
            continue
        sx, tx = e["start_px"], e["end_px"]
        if "straight" in e:
            pts = []
        elif len(e["gaps"]) == 1:
            y1 = lane_y[(id(e), 0)]
            pts = [(sx, y1), (tx, y1)]
        else:
            y1 = lane_y[(id(e), 0)]
            y2 = lane_y[(id(e), 1)]
            pts = [(sx, y1), (e["corridor"], y1), (e["corridor"], y2), (tx, y2)]
        start = (sx, e["up"]["y"] + e["up"]["h"])
        end = (tx, e["low"]["y"] + (e["low"]["h"] if e["same"] else 0))
        path = [start] + pts + [end]
        if e["flip"]:                          # the arrow still points from src to dst
            path.reverse()
            e["exit"], e["entry"] = (e["end_fx"], e["end_fy"]), (e["start_fx"], e["start_fy"])
        else:
            e["exit"], e["entry"] = (e["start_fx"], e["start_fy"]), (e["end_fx"], e["end_fy"])
        e["points"] = [(round(px), round(py)) for px, py in path[1:-1]]
        e["path"] = path
    height = y - 2 * GAP_PAD + 20
    return (20, 0, full + 2 * MARGIN - 40, height)


def _spread(row: list[dict], target: dict, gap_x: int) -> None:
    """Place a row left to right as close to each box's target centre as the gap allows, then centre the
    overflow so the row does not drift to one side."""
    x = None
    for b in row:
        want = target[b["name"]] - b["w"] / 2
        if b.get("chain_parent") and x is not None:
            x += b.get("chain_gap", gap_x) - gap_x  # room for the label of the horizontal edge
            want = x                              # straight horizontal edge from the caller on its left
        b["x"] = want if x is None else max(want, x)
        x = b["x"] + b["w"] + gap_x
    drift = sum(b["x"] + b["w"] / 2 - target[b["name"]] for b in row) / len(row)
    for b in row:
        b["x"] -= max(0.0, drift)
        b["cx"] = b["x"] + b["w"] / 2


def _corridors(rows: list[list[dict]], full: float) -> list[list[tuple]]:
    """Free x intervals of each row: the gaps between its boxes plus both outer margins."""
    out = []
    for row in rows:
        xs = sorted((b["x"], b["x"] + b["w"]) for b in row)
        free, last = [], 0.0
        for lo, hi in xs:
            if lo - last > 2 * CORRIDOR_STEP:
                free.append((last, lo))
            last = hi
        free.append((last, full + 2 * MARGIN))
        out.append(free)
    return out


def _intersect(lists: list[list[tuple]]) -> list[tuple]:
    current = lists[0]
    for other in lists[1:]:
        current = [(max(a, c), min(b, d)) for a, b in current for c, d in other if min(b, d) - max(a, c) > 2 * CORRIDOR_STEP]
    return current or [(0.0, 2 * CORRIDOR_STEP)]


def label_position(path: list[tuple], at: str) -> tuple[float, float]:
    """Relative position (-1..1) along the path and a perpendicular offset for an edge label.

    "role": middle of the longest horizontal segment (or of the path), just above the line.
    "mult": 16 px before the arrow end, beside the line.
    """
    seg = [((x1, y1), (x2, y2)) for (x1, y1), (x2, y2) in zip(path, path[1:])]
    lengths = [abs(x2 - x1) + abs(y2 - y1) for (x1, y1), (x2, y2) in seg]
    total = sum(lengths) or 1
    if at == "mult":
        return 2 * (total - 16) / total - 1, 12
    horizontal = [i for i, ((x1, y1), (x2, y2)) in enumerate(seg) if y1 == y2 and x1 != x2]
    i = max(horizontal, key=lambda k: lengths[k]) if horizontal else max(range(len(seg)), key=lambda k: lengths[k])
    dist = sum(lengths[:i]) + lengths[i] / 2
    return 2 * dist / total - 1, -10
