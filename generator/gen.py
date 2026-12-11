import os
import math, uuid, os, csv, json, sys
sys.path.insert(0, os.path.dirname(__file__))
from design import *

OUT = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/outC/J1850_CAN_Bridge"
os.makedirs(OUT, exist_ok=True)
U = lambda: str(uuid.uuid4())
ROOT = U()
LIB = "J2C"
G = 2.54

def q(s): return '"' + str(s).replace('\\', '\\\\').replace('"', '\\"') + '"'
def f(v): return ("%.4f" % v).rstrip("0").rstrip(".") if abs(v) > 1e-9 else "0"

# ====================================================== symbol geometry (lib coords, y up)
def sym_pins(name):
    s = SYMBOLS[name]
    k = s["kind"]
    if k in ("R", "C", "L", "D", "LED", "TVS", "SW"):
        return [("1", "~", -3.81, 0, 0, 1.27), ("2", "~", 3.81, 0, 180, 1.27)]
    if k == "MH":
        return []
    n = max(len(s["left"]), len(s["right"]))
    top = math.ceil((n - 1) / 2) * G
    hw = s["w"] / 2
    pins = []
    for i, (num, nm) in enumerate(s["left"]):
        pins.append((num, nm, -hw - G, top - i * G, 0, G))
    for i, (num, nm) in enumerate(s["right"]):
        pins.append((num, nm, hw + G, top - i * G, 180, G))
    return pins

def box_extent(name):
    s = SYMBOLS[name]
    n = max(len(s["left"]), len(s["right"]))
    top = math.ceil((n - 1) / 2) * G
    return -s["w"] / 2, top + G, s["w"] / 2, top - n * G

STROKE = "(stroke (width 0.254) (type default))"
def graphics(name):
    k = SYMBOLS[name]["kind"]
    out = []
    pl = lambda pts, fill="none": out.append("(polyline (pts " + " ".join(f"(xy {f(x)} {f(y)})" for x, y in pts) + f") {STROKE} (fill (type {fill})))")
    if k == "R":
        out.append(f"(rectangle (start -2.54 1.016) (end 2.54 -1.016) {STROKE} (fill (type none)))")
    elif k == "C":
        pl([(-0.508, 1.524), (-0.508, -1.524)]); pl([(0.508, 1.524), (0.508, -1.524)])
        pl([(-2.54, 0), (-0.508, 0)]); pl([(0.508, 0), (2.54, 0)])
    elif k == "L":
        for i in range(4):
            x0 = -2.54 + i * 1.27
            out.append(f"(arc (start {f(x0)} 0) (mid {f(x0 + 0.635)} 0.635) (end {f(x0 + 1.27)} 0) {STROKE} (fill (type none)))")
    elif k in ("D", "LED", "TVS"):
        pl([(1.27, 1.27), (1.27, -1.27), (-1.27, 0), (1.27, 1.27)])
        if k == "TVS":
            pl([(-0.762, 1.524), (-1.27, 1.27), (-1.27, -1.27), (-1.778, -1.524)])
        else:
            pl([(-1.27, 1.27), (-1.27, -1.27)])
        pl([(-2.54, 0), (-1.27, 0)]); pl([(1.27, 0), (2.54, 0)])
        if k == "LED":
            pl([(-0.508, 1.778), (0.508, 2.794)]); pl([(0.508, 1.778), (1.524, 2.794)])
    elif k == "SW":
        out.append(f"(circle (center -2.032 0) (radius 0.508) {STROKE} (fill (type none)))")
        out.append(f"(circle (center 2.032 0) (radius 0.508) {STROKE} (fill (type none)))")
        pl([(-1.524, 0.508), (2.032, 1.778)])
        pl([(-2.54, 0), (-2.54, 0)])
    elif k == "MH":
        out.append(f"(circle (center 0 0) (radius 1.6) {STROKE} (fill (type none)))")
    else:
        x1, y1, x2, y2 = box_extent(name)
        out.append(f"(rectangle (start {f(x1)} {f(y1)}) (end {f(x2)} {f(y2)}) {STROKE} (fill (type background)))")
    return out

FONT = "(effects (font (size 1.27 1.27)))"
HFONT = "(effects (font (size 1.27 1.27)) hide)"

def lib_symbol(name):
    k = SYMBOLS[name]["kind"]
    box = k not in ("R", "C", "L", "D", "LED", "TVS", "SW", "MH")
    refp = {"R": "R", "C": "C", "L": "L", "D": "D", "LED": "D", "TVS": "D", "SW": "SW", "MH": "H"}.get(k, "U")
    s = [f"(symbol {q(LIB + ':' + name)}"]
    if box:
        s.append("(pin_names (offset 1.016))")
    else:
        s.append("(pin_numbers hide) (pin_names (offset 0) hide)")
    s.append("(exclude_from_sim no) (in_bom yes) (on_board yes)")
    s.append(f"(property \"Reference\" {q(refp)} (at 0 3.81 0) {FONT})")
    s.append(f"(property \"Value\" {q(name)} (at 0 -3.81 0) {FONT})")
    s.append(f"(property \"Footprint\" \"\" (at 0 0 0) {HFONT})")
    s.append(f"(property \"Datasheet\" \"\" (at 0 0 0) {HFONT})")
    s.append(f"(property \"Description\" \"\" (at 0 0 0) {HFONT})")
    s.append(f"(symbol {q(name + '_0_1')} " + " ".join(graphics(name)) + ")")
    pins = []
    for num, nm, x, y, a, ln in sym_pins(name):
        pins.append(f"(pin passive line (at {f(x)} {f(y)} {a}) (length {f(ln)}) (name {q(nm)} {FONT}) (number {q(num)} {FONT}))")
    s.append(f"(symbol {q(name + '_1_1')} " + " ".join(pins) + ")")
    s.append(")")
    return "\n".join(s)

# ====================================================== schematic
def build_schematic():
    sch_items, wires, labels, ncs, texts = [], [], [], [], []
    render = {"symbols": [], "wires": [], "labels": [], "nc": [], "texts": []}
    pin_net_check = {}
    for p in P:
        pos = SCH[p["ref"]]
        X, Y = pos[0], pos[1]
        rot = int(pos[2]) if len(pos) > 2 else 0
        p["sym_uuid"] = U()
        name = p["sym"]
        k = SYMBOLS[name]["kind"]
        box = k not in ("R", "C", "L", "D", "LED", "TVS", "SW", "MH")
        if box:
            x1, y1, x2, y2 = box_extent(name)
            ref_at, val_at = (X + x1, Y - y1 - 1.27), (X + x1, Y - y2 + 2.54)
            just = " (justify left)"
        else:
            ref_at, val_at = (X, Y - 2.54), (X, Y + 2.54)
            just = ""
        props = [
            f"(property \"Reference\" {q(p['ref'])} (at {f(ref_at[0])} {f(ref_at[1])} 0) (effects (font (size 1.27 1.27)){just}))",
            f"(property \"Value\" {q(p['val'])} (at {f(val_at[0])} {f(val_at[1])} 0) (effects (font (size 1.27 1.27)){just}))",
            f"(property \"Footprint\" {q(FP[p['fp']])} (at {f(X)} {f(Y)} 0) {HFONT})",
            f"(property \"Datasheet\" {q(p.get('jlc', ''))} (at {f(X)} {f(Y)} 0) {HFONT})",
            f"(property \"Description\" {q(p['mpn'])} (at {f(X)} {f(Y)} 0) {HFONT})",
            f"(property \"MPN\" {q(p['val'])} (at {f(X)} {f(Y)} 0) {HFONT})",
            f"(property \"LCSC\" {q(p.get('lcsc', ''))} (at {f(X)} {f(Y)} 0) {HFONT})",
            f"(property \"JLCPCB\" {q(p.get('jlc', ''))} (at {f(X)} {f(Y)} 0) {HFONT})",
        ]
        pins_s = " ".join(f"(pin {q(num)} (uuid {q(U())}))" for num, *_ in sym_pins(name))
        sch_items.append(
            f"(symbol (lib_id {q(LIB + ':' + name)}) (at {f(X)} {f(Y)} {rot}) (unit 1) (exclude_from_sim no) "
            f"(in_bom {'no' if k == 'MH' else 'yes'}) (on_board yes) (dnp no) (uuid {q(p['sym_uuid'])})\n  "
            + "\n  ".join(props) + f"\n  {pins_s}\n  (instances (project {q(PROJECT)} (path {q('/' + ROOT)} (reference {q(p['ref'])}) (unit 1)))))")
        render["symbols"].append((p, X, Y, ref_at, val_at, box))
        for num, nm, x, y, a, ln in sym_pins(name):
            px, py = X + x, Y - y
            left = a == 0
            net = p["pins"].get(num)
            if net:
                ex = px - G if left else px + G
                wires.append(f"(wire (pts (xy {f(px)} {f(py)}) (xy {f(ex)} {f(py)})) (stroke (width 0) (type default)) (uuid {q(U())}))")
                ang = 180 if left else 0
                labels.append(f"(label {q(net)} (at {f(ex)} {f(py)} {ang}) (fields_autoplaced yes) (effects (font (size 1.27 1.27)) (justify {'right' if left else 'left'} bottom)) (uuid {q(U())}))")
                render["wires"].append((px, py, ex, py)); render["labels"].append((net, ex, py, left))
                pin_net_check[(p["ref"], num)] = (net, ex, py)
            else:
                assert num in NO_CONNECT.get(p["ref"], []), (p["ref"], num)
                ncs.append(f"(no_connect (at {f(px)} {f(py)}) (uuid {q(U())}))")
                render["nc"].append((px, py))
    for t, x, y in SCH_TEXT:
        texts.append(f"(text {q(t)} (exclude_from_sim no) (at {f(x)} {f(y)} 0) (effects (font (size 2.54 2.54) (thickness 0.508) (bold yes)) (justify left bottom)) (uuid {q(U())}))")
        render["texts"].append((t, x, y))
    notes = SCH_NOTES
    for i, t in enumerate(notes):
        texts.append(f"(text {q(t)} (exclude_from_sim no) (at 22.86 {f(355.6 + i * 5.08)} 0) (effects (font (size 1.778 1.778)) (justify left bottom)) (uuid {q(U())}))")
        render["texts"].append((t, 254, 279.4 + i * 5.08))
    used = sorted({p["sym"] for p in P})
    s = [f"(kicad_sch (version 20231120) (generator \"eeschema\") (generator_version \"8.0\")",
         f"(uuid {q(ROOT)})", "(paper \"A2\")",
         f"(title_block (title \"J1850 VPW to CAN Bridge\") (date \"2026-12-03\") (rev \"C\") (comment 1 \"ESP32 + STM32G031K8 (J1850 VPW) + TCAN334G\"))",
         "(lib_symbols"] + [lib_symbol(n) for n in used] + [")"]
    s += wires + labels + ncs + texts + sch_items
    s.append(f"(sheet_instances (path \"/\" (page \"1\")))")
    s.append(")")
    open(f"{OUT}/{PROJECT}.kicad_sch", "w").write("\n".join(s) + "\n")
    return render, pin_net_check

def build_project():
    pro = {
        "board": {"design_settings": {"rules": {"min_clearance": 0.15, "min_copper_edge_clearance": 0.3, "min_track_width": 0.2, "min_via_diameter": 0.6,
                                                "min_through_hole_diameter": 0.3, "min_hole_clearance": 0.25}}},
        "meta": {"filename": f"{PROJECT}.kicad_pro", "version": 1},
        "net_settings": {
            "classes": [
                {"name": "Default", "clearance": 0.15, "track_width": 0.2, "via_diameter": 0.6, "via_drill": 0.3,
                 "diff_pair_width": 0.2, "diff_pair_gap": 0.25, "wire_width": 6, "bus_width": 12, "line_style": 0,
                 "microvia_diameter": 0.3, "microvia_drill": 0.1, "pcb_color": "rgba(0, 0, 0, 0.000)",
                 "schematic_color": "rgba(0, 0, 0, 0.000)", "priority": 2147483647},
                {"name": "Power", "clearance": 0.15, "track_width": 0.5, "via_diameter": 0.6, "via_drill": 0.3,
                 "diff_pair_width": 0.2, "diff_pair_gap": 0.25, "wire_width": 6, "bus_width": 12, "line_style": 0,
                 "microvia_diameter": 0.3, "microvia_drill": 0.1, "pcb_color": "rgba(0, 0, 0, 0.000)",
                 "schematic_color": "rgba(0, 0, 0, 0.000)", "priority": 0}],
            "meta": {"version": 3},
            "netclass_patterns": [{"netclass": "Power", "pattern": n} for n in
                                  ["VBAT_IN", "VBAT", "+5V", "+3V3", "BUCK_SW", "8V0", "8V0_IN", "VPW_DRV", "VPW_D", "VPW_INT"]]},
        "schematic": {"legacy_lib_dir": "", "legacy_lib_list": []},
        "sheets": [[ROOT, "Root"]],
    }
    open(f"{OUT}/{PROJECT}.kicad_pro", "w").write(json.dumps(pro, indent=2))

def build_bom(path=None):
    groups = {}
    for p in P:
        if p["sym"] == "MH":
            continue
        k = (p["val"], FP[p["fp"]], p["mpn"], p.get("lcsc", ""), p.get("jlc", ""),
             bool(p.get("dnp")), p.get("order_note", ""))
        groups.setdefault(k, []).append(p["ref"])
    def keyf(r):
        import re
        m = re.match(r"([A-Z]+)(\d+)", r); return (m.group(1), int(m.group(2)))
    rows = sorted(((sorted(v, key=keyf), k) for k, v in groups.items()), key=lambda t: keyf(t[0][0]))
    with open(path or f"{OUT}/BOM.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["Qty", "References", "Value", "Footprint", "LCSC", "JLCPCB", "Fit", "Part / notes"])
        for refs, (val, fp, mpn, lcsc, jlc, dnp, note) in rows:
            text = mpn
            if note:
                text = f"{mpn} [{note}]" if mpn else note
            w.writerow([len(refs), " ".join(refs), val, fp.split(":")[1], lcsc, jlc,
                        "DNP" if dnp else "yes", text])
    return rows

if __name__ == "__main__":
    build_schematic()
    build_project()
    rows = build_bom()
    print("parts", len(P), "bom lines", len(rows))
