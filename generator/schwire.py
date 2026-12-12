"""Wired KiCad 8 schematic builder: real wires, power symbols, junctions, net labels.

2-pin parts get orientation variants instead of symbol rotation (no ambiguity about KiCad's
rotation sign): H = pin1 left, HR = pin1 right, V = pin1 top, VR = pin1 bottom.
"""
import math, uuid
from design import SYMBOLS, FP, P, PROJECT

G = 2.54
GRID = 1.27  # KiCad schematic grid; pin ends and part origins snap here
LIB = "J2C"
TWO_PIN = ("R", "C", "L", "D", "LED", "TVS", "SW")
POWER_NETS = {"GND": "GND", "+3V3": "P3V3", "VBAT": "VBAT", "8V0": "P8V0",
               "3V3_SW": "P3V3_SW", "VBAT_SW": "VBAT_SW"}

def U(): return str(uuid.uuid4())
def q(s): return '"' + str(s).replace('\\', '\\\\').replace('"', '\\"') + '"'
def f(v):
    s = ("%.4f" % v).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s
def R(v): return round(v, 3)
def snap_grid(v):
    return round(round(v / GRID) * GRID, 4)
def pt(x, y): return (R(snap_grid(x)), R(snap_grid(y)))

# ------------------------------------------------------------------ geometry of symbols (lib coords, y up)
def _xf(orient):
    return {"H": lambda x, y: (x, y), "HR": lambda x, y: (-x, y),
            "V": lambda x, y: (y, -x), "VR": lambda x, y: (-y, x)}[orient]

def lib_name(sym, orient):
    return f"{sym}_{orient}" if SYMBOLS[sym]["kind"] in TWO_PIN else sym

def box_extent(sym):
    s = SYMBOLS[sym]
    n = max(len(s["left"]), len(s["right"]))
    top = math.ceil((n - 1) / 2) * G
    return -s["w"] / 2, top + G, s["w"] / 2, top - n * G

def lib_pins(sym, orient="H"):
    """[(num, name, x, y, angle, length)] in lib coords"""
    k = SYMBOLS[sym]["kind"]
    if k in TWO_PIN:
        t = _xf(orient)
        out = []
        for num, x in (("1", -3.81), ("2", 3.81)):
            px, py = t(x, 0)
            if px < -0.1: a = 0
            elif px > 0.1: a = 180
            elif py > 0.1: a = 270
            else: a = 90
            out.append((num, "~", px, py, a, 1.27))
        return out
    if k == "MH":
        return []
    s = SYMBOLS[sym]
    n = max(len(s["left"]), len(s["right"]))
    top = math.ceil((n - 1) / 2) * G
    hw = s["w"] / 2
    out = [(num, nm, -hw - G, top - i * G, 0, G) for i, (num, nm) in enumerate(s["left"])]
    out += [(num, nm, hw + G, top - i * G, 180, G) for i, (num, nm) in enumerate(s["right"])]
    return out

STROKE = "(stroke (width 0.254) (type default))"
def _two_pin_graphics(kind, orient):
    t = _xf(orient)
    out = []
    def pl(pts, fill="none"):
        out.append("(polyline (pts " + " ".join(f"(xy {f(a)} {f(b)})" for a, b in (t(*p) for p in pts)) + f") {STROKE} (fill (type {fill})))")
    if kind == "R":
        a, b = t(-2.54, 1.016), t(2.54, -1.016)
        out.append(f"(rectangle (start {f(a[0])} {f(a[1])}) (end {f(b[0])} {f(b[1])}) {STROKE} (fill (type none)))")
    elif kind == "C":
        pl([(-0.508, 1.524), (-0.508, -1.524)]); pl([(0.508, 1.524), (0.508, -1.524)])
        pl([(-2.54, 0), (-0.508, 0)]); pl([(0.508, 0), (2.54, 0)])
    elif kind == "L":
        for i in range(4):
            x0 = -2.54 + i * 1.27
            s_, m_, e_ = t(x0, 0), t(x0 + 0.635, 0.635), t(x0 + 1.27, 0)
            out.append(f"(arc (start {f(s_[0])} {f(s_[1])}) (mid {f(m_[0])} {f(m_[1])}) (end {f(e_[0])} {f(e_[1])}) {STROKE} (fill (type none)))")
    elif kind in ("D", "LED", "TVS"):
        pl([(1.27, 1.27), (1.27, -1.27), (-1.27, 0), (1.27, 1.27)])
        if kind == "TVS": pl([(-0.762, 1.524), (-1.27, 1.27), (-1.27, -1.27), (-1.778, -1.524)])
        else: pl([(-1.27, 1.27), (-1.27, -1.27)])
        pl([(-2.54, 0), (-1.27, 0)]); pl([(1.27, 0), (2.54, 0)])
        if kind == "LED":
            pl([(-0.508, 1.778), (0.508, 2.794)]); pl([(0.508, 1.778), (1.524, 2.794)])
    elif kind == "SW":
        for cx in (-2.032, 2.032):
            c = t(cx, 0)
            out.append(f"(circle (center {f(c[0])} {f(c[1])}) (radius 0.508) {STROKE} (fill (type none)))")
        pl([(-1.524, 0.508), (2.032, 1.778)])
        pl([(-2.54, 0), (-2.54, 0)])
    return out

FONT = "(effects (font (size 1.27 1.27)))"
HFONT = "(effects (font (size 1.27 1.27)) hide)"

def _dual_mos_graphics(p_channel):
    """Two enhancement MOSFETs in the SOT-363 pinout. Pin ends stay at x=±6.35.
    Each one is the usual symbol: gate bar, three channel segments, bulk, source arrow.
    FET1 (top): source pin 1, gate pin 2, drain pin 6.
    FET2 (bottom): drain pin 3, source pin 4, gate pin 5.
    The arrow points into the channel for N and out of the channel for P."""
    def pl(pts, fill="none"):
        body = " ".join(f"(xy {f(x)} {f(y)})" for x, y in pts)
        return f"(polyline (pts {body}) {STROKE} (fill (type {fill})))"
    # KiCad Q_NMOS body, gate left / drain up / source down, scaled to fit the pin pitch.
    scale = 0.72
    src = (2.54 * scale, -2.54 * scale)
    ox, oy = 0.4 - src[0], 2.54 - src[1]
    prims = [
        ([(0.254, 1.905), (0.254, -1.905)], "none"),
        ([(0.254, 0), (-2.54, 0)], "none"),
        ([(0.762, 2.286), (0.762, 1.27)], "none"),
        ([(0.762, 0.508), (0.762, -0.508)], "none"),
        ([(0.762, -1.27), (0.762, -2.286)], "none"),
        ([(0.762, 1.778), (3.05, 1.778), (3.05, -1.778), (0.762, -1.778)], "none"),
        ([(2.54, 1.778), (2.54, 2.54)], "none"),
        ([(2.54, -2.54), (2.54, 0), (0.762, 0)], "none"),
    ]
    if p_channel:
        prims.append(([(2.15, 0), (1.20, 0.40), (1.20, -0.40), (2.15, 0)], "outline"))
    else:
        prims.append(([(1.02, 0), (2.05, 0.40), (2.05, -0.40), (1.02, 0)], "outline"))

    def placed(pts, flip):
        out = []
        for x, y in pts:
            X, Y = ox + x * scale, oy + y * scale
            if flip:
                X, Y = -X, -Y
            out.append((X, Y))
        return out

    # Package outline. Pin leads cross the left and right edges; both FETs stay inside.
    g = ["(rectangle (start -5.7 6.6) (end 5.7 -6.6) " + STROKE + " (fill (type none)))"]
    for flip in (False, True):
        for pts, fill in prims:
            g.append(pl(placed(pts, flip), fill))
        drain, gate, source = (placed([p], flip)[0] for p in ((2.54, 2.54), (-2.54, 0), (2.54, -2.54)))
        if not flip:
            g.append(pl([source, (-6.35, 2.54)]))
            g.append(pl([drain, (4.3, drain[1]), (4.3, 2.54), (6.35, 2.54)]))
            g.append(pl([gate, (-5.0, gate[1]), (-5.0, 0), (-6.35, 0)]))
        else:
            g.append(pl([source, (6.35, -2.54)]))
            g.append(pl([drain, (-4.3, drain[1]), (-4.3, -2.54), (-6.35, -2.54)]))
            g.append(pl([gate, (5.0, gate[1]), (5.0, 0), (6.35, 0)]))
    return g

def lib_symbol(sym, orient):
    k = SYMBOLS[sym]["kind"]
    name = lib_name(sym, orient)
    two = k in TWO_PIN
    refp = {"R": "R", "C": "C", "L": "L", "D": "D", "LED": "D", "TVS": "D", "SW": "SW", "MH": "H"}.get(k, "U")
    s = [f"(symbol {q(LIB + ':' + name)}"]
    s.append("(pin_numbers hide) (pin_names (offset 0) hide)" if two or k == "MH" else "(pin_names (offset 1.016))")
    s.append("(exclude_from_sim no) (in_bom yes) (on_board yes)")
    for pn, pv, hid in (("Reference", refp, False), ("Value", sym, False), ("Footprint", "", True), ("Datasheet", "", True), ("Description", "", True)):
        s.append(f"(property {q(pn)} {q(pv)} (at 0 0 0) {HFONT if hid else FONT})")
    if two:
        g = _two_pin_graphics(k, orient)
    elif k == "MH":
        g = [f"(circle (center 0 0) (radius 1.6) {STROKE} (fill (type none)))"]
    elif sym in ("DNMOS", "DPMOS"):
        g = _dual_mos_graphics(sym == "DPMOS")
    else:
        x1, y1, x2, y2 = box_extent(sym)
        g = [f"(rectangle (start {f(x1)} {f(y1)}) (end {f(x2)} {f(y2)}) {STROKE} (fill (type background)))"]
    s.append(f"(symbol {q(name + '_0_1')} " + " ".join(g) + ")")
    pins = [f"(pin passive line (at {f(x)} {f(y)} {a}) (length {f(ln)}) (name {q(nm)} {FONT}) (number {q(num)} {FONT}))"
            for num, nm, x, y, a, ln in lib_pins(sym, orient)]
    s.append(f"(symbol {q(name + '_1_1')} " + " ".join(pins) + ")")
    s.append(")")
    return "\n".join(s)

def power_lib(net):
    name = POWER_NETS[net]
    if net == "GND":
        g = f"(polyline (pts (xy 0 0) (xy 0 -1.27) (xy 1.27 -1.27) (xy 0 -2.54) (xy -1.27 -1.27) (xy 0 -1.27)) {STROKE} (fill (type none)))"
        pin = f"(pin power_in line (at 0 0 270) (length 0) hide (name {q(net)} {FONT}) (number \"1\" {FONT}))"
        vy = -3.81
    else:
        g = (f"(polyline (pts (xy 0 0) (xy 0 1.27)) {STROKE} (fill (type none))) "
             f"(polyline (pts (xy -1.016 1.27) (xy 1.016 1.27)) {STROKE} (fill (type none))) "
             f"(polyline (pts (xy -0.762 1.27) (xy 0 2.286) (xy 0.762 1.27)) {STROKE} (fill (type none)))")
        pin = f"(pin power_in line (at 0 0 90) (length 0) hide (name {q(net)} {FONT}) (number \"1\" {FONT}))"
        vy = 3.556
    return (f"(symbol {q(LIB + ':' + name)} (power) (pin_names (offset 0)) (exclude_from_sim no) (in_bom yes) (on_board yes)\n"
            f"(property \"Reference\" \"#PWR\" (at 0 0 0) {HFONT}) (property \"Value\" {q(net)} (at 0 {f(vy)} 0) {FONT})\n"
            f"(property \"Footprint\" \"\" (at 0 0 0) {HFONT}) (property \"Datasheet\" \"\" (at 0 0 0) {HFONT}) (property \"Description\" \"\" (at 0 0 0) {HFONT})\n"
            f"(symbol {q(name + '_0_1')} {g}) (symbol {q(name + '_1_1')} {pin}))")

# ------------------------------------------------------------------ the sheet
class Sheet:
    def __init__(self):
        self.parts = {}            # ref -> (x, y, orient)
        self.wires = []            # [(p1, p2)]
        self.power = []            # [(net, (x, y))]
        self.labels = []           # [(net, (x, y), side)]
        self.texts = []            # [(text, x, y, size, bold)]
        self.pmap = {p["ref"]: p for p in P}

    def part(self, ref, x, y, orient="H"):
        self.parts[ref] = (R(snap_grid(x)), R(snap_grid(y)), orient)

    def p(self, ref, num):
        x, y, o = self.parts[ref]
        for n, nm, px, py, a, ln in lib_pins(self.pmap[ref]["sym"], o):
            if n == num:
                return pt(x + px, y - py)
        raise KeyError((ref, num))

    def side(self, ref, num):
        x, y, o = self.parts[ref]
        for n, nm, px, py, a, ln in lib_pins(self.pmap[ref]["sym"], o):
            if n == num:
                return {0: "L", 180: "R", 270: "U", 90: "D"}[a]

    def w(self, *pts):
        pts = [pt(*p) for p in pts]
        for a, b in zip(pts, pts[1:]):
            assert a[0] == b[0] or a[1] == b[1], ("non-orthogonal wire", a, b)
            if a != b:
                self.wires.append((a, b))
        return pts[-1]

    def pwr(self, net, at):
        self.power.append((net, pt(*at)))

    def gnd(self, at, dy=G):
        """wire down from 'at' by dy and place a GND symbol"""
        end = pt(at[0], at[1] + dy)
        if dy: self.w(at, end)
        self.pwr("GND", end)
        return end

    def rail(self, net, at, dy=-G):
        end = pt(at[0], at[1] + dy)
        if dy: self.w(at, end)
        self.pwr(net, end)
        return end

    def label(self, net, at, side="R"):
        self.labels.append((net, pt(*at), side))

    def stub(self, ref, num, net, n=1):
        """short wire away from the body + net label"""
        x, y = self.p(ref, num)
        sd = self.side(ref, num)
        d = n * G
        end = {"L": (x - d, y), "R": (x + d, y), "U": (x, y - d), "D": (x, y + d)}[sd]
        self.w((x, y), end)
        self.label(net, end, "L" if sd == "L" else "R")
        return end

    def text(self, t, x, y, size=2.54, bold=True):
        self.texts.append((t, x, y, size, bold))

    # -------------------------------------------------------------- finalisation
    def pin_points(self):
        out = []
        for ref, (x, y, o) in self.parts.items():
            for n, nm, px, py, a, ln in lib_pins(self.pmap[ref]["sym"], o):
                out.append((ref, n, pt(x + px, y - py)))
        return out

    def split_wires(self):
        """split wires wherever another connection point lies on their interior (T-joins)"""
        pts = set()
        for a, b in self.wires: pts.add(a); pts.add(b)
        for _, _, p in self.pin_points(): pts.add(p)
        for _, p in self.power: pts.add(p)
        for _, p, _ in self.labels: pts.add(p)
        out = []
        for a, b in self.wires:
            inner = [p for p in pts if p != a and p != b and _on_seg(p, a, b)]
            seq = sorted([a, b] + inner, key=lambda p: (p[0] - a[0]) ** 2 + (p[1] - a[1]) ** 2)
            out += [(s, e) for s, e in zip(seq, seq[1:]) if s != e]
        # drop exact duplicates
        seen, res = set(), []
        for a, b in out:
            k = tuple(sorted([a, b]))
            if k not in seen:
                seen.add(k); res.append((a, b))
        self.wires = res

    def junctions(self):
        cnt = {}
        for a, b in self.wires:
            cnt[a] = cnt.get(a, 0) + 1; cnt[b] = cnt.get(b, 0) + 1
        pinp = {}
        for _, _, p in self.pin_points(): pinp[p] = pinp.get(p, 0) + 1
        for _, p in self.power: pinp[p] = pinp.get(p, 0) + 1
        return sorted(p for p, c in cnt.items() if c + pinp.get(p, 0) >= 3 and c >= 2)

def _on_seg(p, a, b):
    if a[0] == b[0] == p[0]:
        return min(a[1], b[1]) < p[1] < max(a[1], b[1])
    if a[1] == b[1] == p[1]:
        return min(a[0], b[0]) < p[0] < max(a[0], b[0])
    return False

# ------------------------------------------------------------------ KiCad file writer
def write(sheet, path, notes, title_comment, root=None):
    sheet.split_wires()
    root = root or U()
    used = {}
    for ref, (x, y, o) in sheet.parts.items():
        sym = sheet.pmap[ref]["sym"]
        used[lib_name(sym, o)] = (sym, o)
    libs = [lib_symbol(s, o) for _, (s, o) in sorted(used.items())]
    libs += [power_lib(n) for n in sorted({n for n, _ in sheet.power})]
    body = []
    for a, b in sheet.wires:
        body.append(f"(wire (pts (xy {f(a[0])} {f(a[1])}) (xy {f(b[0])} {f(b[1])})) (stroke (width 0) (type default)) (uuid {q(U())}))")
    for j in sheet.junctions():
        body.append(f"(junction (at {f(j[0])} {f(j[1])}) (diameter 0) (color 0 0 0 0) (uuid {q(U())}))")
    for net, p, side in sheet.labels:
        ang, just = (180, "right") if side == "L" else (0, "left")
        body.append(f"(label {q(net)} (at {f(p[0])} {f(p[1])} {ang}) (fields_autoplaced yes) (effects (font (size 1.27 1.27)) (justify {just} bottom)) (uuid {q(U())}))")
    # no-connect flags on unconnected pins
    from design import NO_CONNECT
    for ref, num, p in sheet.pin_points():
        if num in NO_CONNECT.get(ref, []):
            body.append(f"(no_connect (at {f(p[0])} {f(p[1])}) (uuid {q(U())}))")
    for t, x, y, size, bold in sheet.texts:
        b = " (thickness 0.508) (bold yes)" if bold else ""
        body.append(f"(text {q(t)} (exclude_from_sim no) (at {f(x)} {f(y)} 0) (effects (font (size {size} {size}){b}) (justify left bottom)) (uuid {q(U())}))")
    for i, t in enumerate(notes):
        body.append(f"(text {q(t)} (exclude_from_sim no) (at 22.86 {f(355.6 + i * 5.08)} 0) (effects (font (size 1.778 1.778)) (justify left bottom)) (uuid {q(U())}))")
    # power symbols
    for i, (net, p) in enumerate(sheet.power, 1):
        name = POWER_NETS[net]
        vy = p[1] + 3.81 if net == "GND" else p[1] - 3.556
        body.append(
            f"(symbol (lib_id {q(LIB + ':' + name)}) (at {f(p[0])} {f(p[1])} 0) (unit 1) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (uuid {q(U())})\n"
            f"  (property \"Reference\" \"#PWR{i:03d}\" (at {f(p[0])} {f(p[1])} 0) {HFONT})\n"
            f"  (property \"Value\" {q(net)} (at {f(p[0])} {f(vy)} 0) {FONT})\n"
            f"  (property \"Footprint\" \"\" (at {f(p[0])} {f(p[1])} 0) {HFONT}) (property \"Datasheet\" \"\" (at {f(p[0])} {f(p[1])} 0) {HFONT})\n"
            f"  (property \"Description\" \"\" (at {f(p[0])} {f(p[1])} 0) {HFONT})\n"
            f"  (pin \"1\" (uuid {q(U())}))\n"
            f"  (instances (project {q(PROJECT)} (path {q('/' + root)} (reference \"#PWR{i:03d}\") (unit 1)))))")
    # parts
    for p in P:
        x, y, o = sheet.parts[p["ref"]]
        sym = p["sym"]; k = SYMBOLS[sym]["kind"]
        name = lib_name(sym, o)
        if k in TWO_PIN:
            if o in ("V", "VR"): ref_at, val_at, just = (x + 2.032, y - 0.635), (x + 2.032, y + 1.905), " (justify left)"
            else: ref_at, val_at, just = (x, y - 2.286), (x, y + 2.794), ""
        elif k == "MH":
            ref_at, val_at, just = (x, y - 2.54), (x, y + 3.81), ""
        else:
            x1, y1, x2, y2 = box_extent(sym)
            ref_at, val_at, just = (x + x1, y - y1 - 1.27), (x + x1, y - y2 + 2.54), " (justify left)"
        props = [
            f"(property \"Reference\" {q(p['ref'])} (at {f(ref_at[0])} {f(ref_at[1])} 0) (effects (font (size 1.27 1.27)){just}))",
            f"(property \"Value\" {q(p['val'])} (at {f(val_at[0])} {f(val_at[1])} 0) (effects (font (size 1.27 1.27)){just}))",
            f"(property \"Footprint\" {q(FP[p['fp']])} (at {f(x)} {f(y)} 0) {HFONT})",
            f"(property \"Datasheet\" {q(p.get('jlc', ''))} (at {f(x)} {f(y)} 0) {HFONT})",
            f"(property \"Description\" {q(p['mpn'])} (at {f(x)} {f(y)} 0) {HFONT})",
            f"(property \"MPN\" {q(p['val'])} (at {f(x)} {f(y)} 0) {HFONT})",
            f"(property \"LCSC\" {q(p.get('lcsc', ''))} (at {f(x)} {f(y)} 0) {HFONT})",
            f"(property \"JLCPCB\" {q(p.get('jlc', ''))} (at {f(x)} {f(y)} 0) {HFONT})",
        ]
        pins_s = " ".join(f"(pin {q(n)} (uuid {q(U())}))" for n, *_ in lib_pins(sym, o))
        body.append(
            f"(symbol (lib_id {q(LIB + ':' + name)}) (at {f(x)} {f(y)} 0) (unit 1) (exclude_from_sim no) "
            f"(in_bom {'no' if k == 'MH' else 'yes'}) (on_board yes) (dnp {'yes' if p.get('dnp') else 'no'}) (uuid {q(p['sym_uuid'])})\n  "
            + "\n  ".join(props) + f"\n  {pins_s}\n  (instances (project {q(PROJECT)} (path {q('/' + root)} (reference {q(p['ref'])}) (unit 1)))))")
    s = ["(kicad_sch (version 20231120) (generator \"eeschema\") (generator_version \"8.0\")",
         f"(uuid {q(root)})", "(paper \"A2\")",
         f"(title_block (title \"J1850 VPW to CAN Bridge\") (date \"2026-12-10\") (rev \"C\") (comment 1 {q(title_comment)}))",
         "(lib_symbols"] + libs + [")"] + body + ["(sheet_instances (path \"/\" (page \"1\")))", ")"]
    open(path, "w").write("\n".join(s) + "\n")
    return root

# ------------------------------------------------------------------ connectivity extraction (KiCad rules)
def extract(sheet):
    """returns {(ref,pin): net_key} using wires, coincident points, labels (by name) and power symbols (by name)"""
    parent = {}
    def find(a):
        while parent.setdefault(a, a) != a:
            parent[a] = parent[parent[a]]; a = parent[a]
        return a
    def uni(a, b): parent[find(a)] = find(b)
    for a, b in sheet.wires: uni(("pt", a), ("pt", b))
    for ref, n, p in sheet.pin_points(): uni(("pin", ref, n), ("pt", p))
    for net, p in sheet.power: uni(("net", net), ("pt", p))
    for net, p, _ in sheet.labels: uni(("net", net), ("pt", p))
    return {(ref, n): find(("pin", ref, n)) for ref, n, _ in sheet.pin_points()}, find

def problems(sheet):
    """geometry problems KiCad would treat differently from intent"""
    out = []
    pins = sheet.pin_points()
    wire_ends = {}
    for a, b in sheet.wires:
        wire_ends[a] = wire_ends.get(a, 0) + 1; wire_ends[b] = wire_ends.get(b, 0) + 1
    # dangling wire ends (not at a pin/label/power/other wire)
    anchors = {p for _, _, p in pins} | {p for _, p in sheet.power} | {p for _, p, _ in sheet.labels}
    for p, c in wire_ends.items():
        if c == 1 and p not in anchors:
            out.append(f"dangling wire end at {p}")
    # collinear overlapping wires
    for i, (a, b) in enumerate(sheet.wires):
        for c, d in sheet.wires[i + 1:]:
            if a[0] == b[0] == c[0] == d[0]:
                lo1, hi1 = sorted([a[1], b[1]]); lo2, hi2 = sorted([c[1], d[1]])
                if min(hi1, hi2) - max(lo1, lo2) > 0.01: out.append(f"overlapping vertical wires at x={a[0]}")
            if a[1] == b[1] == c[1] == d[1]:
                lo1, hi1 = sorted([a[0], b[0]]); lo2, hi2 = sorted([c[0], d[0]])
                if min(hi1, hi2) - max(lo1, lo2) > 0.01: out.append(f"overlapping horizontal wires at y={a[1]}")
    # pins of different parts touching (unintended pin-to-pin)
    seen = {}
    for ref, n, p in pins:
        seen.setdefault(p, []).append((ref, n))
    return out, seen
