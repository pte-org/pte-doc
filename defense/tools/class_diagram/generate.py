"""Generate UML class-diagram tabs for Report 4 from the Java sources.

    python -I tools/class_diagram/generate.py            # every spec in specs/
    python -I tools/class_diagram/generate.py 3.6.1.1    # specs whose file name starts with 3.6.1.1

A spec (specs/<figure>.json) names the classes of one function and the members to show; everything
else (types, signatures, visibility, relationships) is read from pte-api. Output: Diagram-generated/
class-diagrams.drawio, one tab per spec, with the tab id and name of the Report 4 tab it replaces.
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I drops the script folder
from route import label_position, place  # noqa: E402

HERE = Path(__file__).resolve().parent
DEFENSE = HERE.parent.parent
JAVA_ROOT = DEFENSE.parent.parent / "pte-api" / "app" / "src" / "main" / "java"
SPECS = HERE / "specs"
OUTPUT = DEFENSE / "Diagram-generated" / "class-diagrams.drawio"

ROW_OF = {"controller": 0, "service": 1, "worker": 1, "interface": 2, "repository": 2, "entity": 3, "class": 3}
VISIBILITY = {"private": "-", "protected": "#", "public": "+", "": "~"}
COLLECTIONS = {"List", "Set", "Collection", "Iterable", "Stream"}
FONT_PX, LINE_PX, PAD_X, GAP_X, GAP_Y, MAX_BOX_W = 7.6, 20, 24, 90, 110, 420
LABEL_PX = 7.2    # width of one character of a 12 px edge label
MAX_ROW_W = 1500   # a row wider than this no longer fits a portrait page at a readable scale
BOX_STYLE = ("verticalAlign=top;align=left;overflow=fill;whiteSpace=wrap;html=1;fontFamily=Arial;fontSize=14;"
             "fillColor=#FFFFFF;strokeColor=#000000;")
EDGE_BASE = ("fontFamily=Arial;html=1;fontSize=13;labelBackgroundColor=#FFFFFF;edgeStyle=none;rounded=0;"
             "endSize=10;exitPerimeter=0;entryPerimeter=0;")


# ---------------------------------------------------------------- Java reading
class JavaClass:
    def __init__(self, name: str, path: Path):
        self.name, self.path = name, path
        src = path.read_text(encoding="utf-8")
        self.source = re.sub(r"/\*.*?\*/|//[^\n]*", "", src, flags=re.S)
        m = re.search(rf"\b(class|interface|record|enum)\s+{name}\b([^{{]*){{", self.source)
        ext = re.search(r"\bextends\s+([\w.]+)", m.group(2)) if m else None
        self.parent = ext.group(1) if ext and m.group(1) == "class" else None
        self.is_interface = bool(m) and m.group(1) == "interface"
        self.fields = self._fields()
        self.methods = self._methods()

    def _body_lines(self):
        """Yield (annotations, line) for lines directly inside the class body (brace depth 1)."""
        depth, notes = 0, []
        for line in self.source.splitlines():
            stripped = line.strip()
            if depth == 1:
                if stripped.startswith("@"):
                    notes.append(stripped)
                elif stripped:
                    yield " ".join(notes), stripped
                    notes = []
            depth += line.count("{") - line.count("}")

    def _fields(self) -> dict[str, dict]:
        out = {}
        for notes, line in self._body_lines():
            m = re.match(r"(?:(private|protected|public)\s+)?((?:static\s+|final\s+|transient\s+)*)"
                         r"([\w.]+(?:<[^;=()]*>)?(?:\[\])?)\s+(\w+)\s*(?:=[^;]*)?;", line)
            if m and "static" not in m.group(2):
                out[m.group(4)] = {"vis": m.group(1) or "", "type": m.group(3), "notes": notes}
        return out

    def _methods(self) -> dict[str, dict]:
        out = {}
        pattern = re.compile(r"^\s*(public|protected|private)?\s*(?:static\s+)?(?:final\s+)?(?:<[^>]+>\s+)?"
                             r"([\w.]+(?:<[^()]*?>)?(?:\[\])?)\s+(\w+)\s*\(", re.M)
        for m in pattern.finditer(self.source):
            if m.group(2) in ("new", "return", "else", "throw") or m.group(3) in out:
                continue
            params = self._params(m.end())
            vis = m.group(1) or ("public" if self.is_interface else "")
            out[m.group(3)] = {"vis": vis, "ret": m.group(2), "params": params}
        return out

    def _params(self, start: int) -> list[tuple[str, str]]:
        depth, i = 1, start
        while depth and i < len(self.source):
            depth += {"(": 1, ")": -1}.get(self.source[i], 0)
            i += 1
        raw = re.sub(r"@\w+(?:\([^)]*\))?", "", self.source[start:i - 1])
        parts, depth, cur = [], 0, ""
        for ch in raw:
            depth += {"<": 1, ">": -1}.get(ch, 0)
            if ch == "," and depth == 0:
                parts.append(cur); cur = ""
            else:
                cur += ch
        parts.append(cur)
        params = []
        for p in (x.replace("final ", "").split() for x in parts):
            if len(p) >= 2:
                params.append((p[-1], " ".join(p[:-1])))
        return params


_index: dict[str, list[Path]] | None = None


def find_class(name: str) -> JavaClass:
    global _index
    if _index is None:
        _index = {}
        for p in JAVA_ROOT.rglob("*.java"):
            _index.setdefault(p.stem, []).append(p)
    paths = _index.get(name, [])
    if len(paths) != 1:
        raise SystemExit(f"Class {name}: expected one source file, found {len(paths)}")
    return JavaClass(name, paths[0])


def member_field(cls: JavaClass, name: str) -> dict:
    c = cls
    while c:
        if name in c.fields:
            return c.fields[name]
        c = find_class(c.parent) if c.parent else None
    raise SystemExit(f"{cls.name}: no field {name}")


def simple(t: str) -> str:
    return re.sub(r"\b(?:[a-z]\w*\.)+([A-Z]\w*)", r"\1", t).replace(" ", "")


def type_names(t: str) -> list[str]:
    return re.findall(r"[A-Z]\w*", t)


# ---------------------------------------------------------------- diagram model
def build(spec: dict):
    shown = {c["name"]: c for c in spec["classes"]}
    classes = {n: find_class(n) for n in shown}
    boxes, edges = [], []
    for name, c in shown.items():
        jc = classes[name]
        attrs = []
        for f in c.get("fields", []):
            fd = member_field(jc, f)
            attrs.append(f"{VISIBILITY[fd['vis']]} {f}: {simple(fd['type'])}")
        ops = []
        for mname in c.get("methods", []):
            if mname not in jc.methods:
                raise SystemExit(f"{name}: no method {mname}")
            md = jc.methods[mname]
            params = ", ".join(f"{p}: {simple(t)}" for p, t in md["params"])
            ops.append(f"{VISIBILITY[md['vis']]} {mname}({params}): {simple(md['ret'])}")
        boxes.append({"name": name, "stereo": c["stereotype"], "attrs": attrs, "ops": ops})

    linked = set()
    for name in shown:     # associations and compositions from every field in the code, shown or not
        for f, fd in classes[name].fields.items():
            for target in type_names(fd["type"]):
                if target in shown and target != name:
                    many = bool(set(type_names(fd["type"])) & COLLECTIONS)
                    composite = "OneToMany" in fd["notes"] and ("cascade" in fd["notes"] or "orphanRemoval" in fd["notes"])
                    edges.append({"src": name, "dst": target, "kind": "composition" if composite else "association",
                                  "label": f, "dst_mult": "0..*" if many else "1"})
                    linked.add((name, target))
    for link in spec.get("links", []):                # associations by id (no JPA relation in the code)
        edges.append({"src": link["from"], "dst": link["to"], "kind": "association", "label": link["label"],
                      "src_mult": link.get("from_mult", ""), "dst_mult": link.get("to_mult", "")})
        linked.add((link["from"], link["to"]))
    for name in shown:                                # dependencies: any other use in the source
        for target in shown:
            if target != name and (name, target) not in linked and (target, name) not in linked \
                    and re.search(rf"\b{target}\b", classes[name].source):
                edges.append({"src": name, "dst": target, "kind": "dependency", "label": "«use»"})
    return boxes, _essential(edges, shown)


def _essential(edges: list[dict], shown: dict) -> list[dict]:
    """Keep the structure readable: every association and composition, but a «use» only when it adds
    information. A controller's «use» is dropped (it only passes DTOs), and so is any «use» whose target is
    already reachable through the kept edges (a service that uses an entity through its repository)."""
    stereo = {n: c["stereotype"] for n, c in shown.items()}
    kept = [e for e in edges if e["kind"] != "dependency"]
    deps = [e for e in edges if e["kind"] == "dependency" and stereo[e["src"]] != "controller"]
    deps.sort(key=lambda e: 0 if stereo[e["src"]] == "repository" else 1)
    kept = _transitive_reduction(kept)
    for e in deps:
        graph: dict[str, set] = {}
        for k in kept:
            graph.setdefault(k["src"], set()).add(k["dst"])
        seen, todo = set(), [e["src"]]
        while todo:
            n = todo.pop()
            for m in graph.get(n, ()):
                if m not in seen:
                    seen.add(m)
                    todo.append(m)
        if e["dst"] not in seen:
            kept.append(e)
    return kept


def _transitive_reduction(edges: list[dict]) -> list[dict]:
    """Drop an association A -> C when C is also reached through A -> B -> ... -> C. The field stays in A's
    attribute compartment (UML may show a property as an attribute instead of a line), so nothing is lost,
    but the diagram keeps one line per step of the call chain. Compositions are always drawn."""
    graph: dict[str, set] = {}
    for e in edges:
        graph.setdefault(e["src"], set()).add(e["dst"])

    def reachable_without(src: str, dst: str) -> bool:
        todo = [n for n in graph.get(src, ()) if n != dst]
        seen = set(todo)
        while todo:
            n = todo.pop()
            if n == dst:
                return True
            for m in graph.get(n, ()):
                if m not in seen and m != src:
                    seen.add(m)
                    todo.append(m)
        return False

    return [e for e in edges if e["kind"] == "composition" or not reachable_without(e["src"], e["dst"])]


# ---------------------------------------------------------------- layout and XML
def box_label(b: dict) -> str:
    esc = html.escape
    head = f'<p style="margin:4px 0 0 0;text-align:center">«{b["stereo"]}»<br/><b>{esc(b["name"])}</b></p>'
    attrs = "<br/>".join(esc(a) for a in b["attrs"]) or "&nbsp;"
    ops = "<br/>".join(esc(o) for o in b["ops"]) or "&nbsp;"
    body = f'<hr size="1"/><p style="margin:0 6px">{attrs}</p><hr size="1"/><p style="margin:0 6px">{ops}</p>'
    return head + body


def size(b: dict) -> tuple[int, int]:
    """Width fits the longest member up to MAX_BOX_W; longer members wrap and add lines."""
    longest = max([len(b["name"]) + 2, len(b["stereo"]) + 4] + [len(x) for x in b["attrs"] + b["ops"]])
    width = min(MAX_BOX_W, int(longest * FONT_PX + PAD_X))
    per_line = max(1, int((width - PAD_X) / FONT_PX))
    lines = lambda items: max(1, sum(-(-len(x) // per_line) for x in items))
    rows = 2 + lines(b["attrs"]) + lines(b["ops"])
    return width, rows * LINE_PX + 24


def layout(boxes: list[dict], edges: list[dict], spec: dict) -> None:
    for b in boxes:
        b["w"], b["h"] = size(b)
    row_of = _depth_rows(boxes, edges)
    row_of.update(spec.get("rows", {}))
    spec["_frame"] = place(boxes, edges, row_of, GAP_X)


def _depth_rows(boxes: list[dict], edges: list[dict]) -> dict[str, int]:
    """Rows that keep the figure wide rather than tall, so it fits a report page.

    A caller sits above what it calls, except along a call chain: a service called by exactly one
    controller/service is placed in the same row, right of its caller (one straight horizontal line),
    while the row stays narrower than MAX_ROW_W. Repositories and entities always go one row down."""
    by = {b["name"]: b for b in boxes}
    into: dict[str, list] = {n: [] for n in by}
    out: dict[str, list] = {n: [] for n in by}
    for e in edges:
        if e["src"] != e["dst"]:
            into[e["dst"]].append(e["src"])
            out[e["src"]].append(e["dst"])
    # topological order (Kahn); a cycle, if any, is broken by taking the earliest remaining box
    pending = {n: len(set(into[n])) for n in by}
    order, ready = [], [b["name"] for b in boxes if not into[b["name"]]]
    while len(order) < len(by):
        if not ready:
            ready = [next(n for n in (b["name"] for b in boxes) if n not in order)]
        n = ready.pop(0)
        if n in order:
            continue
        order.append(n)
        for m in dict.fromkeys(out[n]):
            pending[m] -= 1
            if pending[m] <= 0 and m not in order:
                ready.append(m)
    chainable = {"controller", "service", "worker"}
    row: dict[str, int] = {}
    width: dict[int, float] = {}
    has_chain_child: set = set()
    for n in order:
        b = by[n]
        parents = [p for p in dict.fromkeys(into[n]) if p in row]
        r = 0
        if len(parents) == 1 and b["stereo"] in chainable and by[parents[0]]["stereo"] in chainable                 and parents[0] not in has_chain_child                 and width.get(row[parents[0]], 0) + b["w"] + 2 * GAP_X <= MAX_ROW_W:
            r = row[parents[0]]
            b["chain_parent"] = parents[0]
            label = next((e["label"] for e in edges if e["src"] == parents[0] and e["dst"] == n), "")
            b["chain_gap"] = max(GAP_X, int(len(label) * LABEL_PX) + 80)   # room for the label on the line
            has_chain_child.add(parents[0])
        elif parents:
            r = max(row[p] for p in parents) + 1
        row[n] = r
        width[r] = width.get(r, -GAP_X) + b["w"] + b.get("chain_gap", GAP_X)
    return row


def edge_style(e: dict) -> str:
    if e["kind"] == "dependency":
        return EDGE_BASE + "dashed=1;endArrow=open;fontStyle=2;"
    if e["kind"] == "composition":
        return EDGE_BASE + "endArrow=open;startArrow=diamondThin;startFill=1;startSize=14;"
    return EDGE_BASE + "endArrow=open;"


def tab_xml(spec: dict, boxes: list[dict], edges: list[dict]) -> str:
    q = lambda s: html.escape(s, quote=True)
    ids = {b["name"]: f"c{i}" for i, b in enumerate(boxes, start=2)}
    fx, fy, fw, fh = spec["_frame"]
    cells = ['<mxCell id="0" />', '<mxCell id="1" parent="0" />',
             f'<mxCell id="frame" value="{q("<b>class</b> " + html.escape(spec["frame"]))}" '
             'style="shape=umlFrame;whiteSpace=wrap;html=1;width=420;height=28;boundedLbl=1;verticalAlign=top;'
             'align=left;spacingLeft=8;spacingTop=2;fontFamily=Arial;fontSize=13;fillColor=none;strokeColor=#000000;'
             f'strokeWidth=1.5;" vertex="1" parent="1"><mxGeometry x="{fx}" y="{fy}" width="{fw}" height="{fh}" '
             'as="geometry" /></mxCell>']
    for b in boxes:
        cells.append(f'<mxCell id="{ids[b["name"]]}" value="{q(box_label(b))}" style="{BOX_STYLE}" vertex="1" '
                     f'parent="1"><mxGeometry x="{b["x"]}" y="{b["y"]}" width="{b["w"]}" height="{b["h"]}" '
                     'as="geometry" /></mxCell>')
    for i, e in enumerate(edges):
        eid = f"e{i}"
        (ex, ey), (nx, ny) = e["exit"], e["entry"]
        style = edge_style(e) + f"exitX={ex:.6f};exitY={ey};entryX={nx:.6f};entryY={ny};"
        points = "".join(f'<mxPoint x="{x}" y="{y}" />' for x, y in e["points"])
        cells.append(f'<mxCell id="{eid}" value="" style="{style}" edge="1" parent="1" source="{ids[e["src"]]}" '
                     f'target="{ids[e["dst"]]}"><mxGeometry relative="1" as="geometry"><Array as="points">{points}'
                     '</Array></mxGeometry></mxCell>')
        labels = [("role", e["label"], "role")]
        if e.get("dst_mult"):
            labels.append(("mult", e["dst_mult"], "mult"))
        for suffix, text, at in labels:
            x, y = label_position(e["path"], at)
            italic = "fontStyle=2;" if e["kind"] == "dependency" and suffix == "role" else ""
            offset = '<mxPoint as="offset" />'
            if e.get("side"):                  # horizontal edge: centre the text just above the line
                if suffix == "role":
                    x, y = 0.0, 0
                    offset = f'<mxPoint x="{-round(len(text) * LABEL_PX / 2)}" y="-16" as="offset" />'
                else:
                    y = 0
                    offset = '<mxPoint x="-14" y="-16" as="offset" />'
            cells.append(f'<mxCell id="{eid}{suffix}" value="{q(text)}" style="edgeLabel;html=1;fontFamily=Arial;'
                         f'fontSize=12;labelBackgroundColor=#FFFFFF;{italic}" vertex="1" connectable="0" '
                         f'parent="{eid}"><mxGeometry x="{x:.4f}" y="{y}" width="1" height="1" relative="1" '
                         f'as="geometry">{offset}</mxGeometry></mxCell>')
    model = ('<mxGraphModel dx="1600" dy="1000" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" '
             'arrows="1" fold="1" page="0" pageScale="1" pageWidth="1654" pageHeight="2339" math="0" shadow="0" '
             'background="#FFFFFF"><root>' + "".join(cells) + "</root></mxGraphModel>")
    return f'<diagram id="{q(spec["tab_id"])}" name="{q(spec["figure"])}">{model}</diagram>'


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    prefix = sys.argv[1] if len(sys.argv) > 1 else ""
    tabs = []
    for path in sorted(SPECS.glob("*.json")):
        if not path.stem.startswith(prefix):
            continue
        spec = json.loads(path.read_text(encoding="utf-8"))
        boxes, edges = build(spec)
        layout(boxes, edges, spec)
        tabs.append(tab_xml(spec, boxes, edges))
        kinds = ", ".join(f"{k} {sum(e['kind'] == k for e in edges)}" for k in ("association", "composition", "dependency"))
        print(f"{path.stem}: {len(boxes)} classes; {kinds}")
    if not tabs:
        print(f"No spec matches '{prefix}' in {SPECS}")
        return 1
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(f'<mxfile host="app.diagrams.net" pages="{len(tabs)}">\n  ' + "\n  ".join(tabs) + "\n</mxfile>\n",
                      encoding="utf-8", newline="\n")
    print(f"Wrote {OUTPUT.relative_to(DEFENSE)} ({len(tabs)} tabs)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
