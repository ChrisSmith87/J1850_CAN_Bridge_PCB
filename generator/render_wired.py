"""PDF render of the wired schematic (same geometry as the .kicad_sch)."""
import sys, math
sys.path.insert(0, "/home/claude/genC")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Arc
from design import SYMBOLS, NO_CONNECT, SCH_NOTES
import schwire
from schwire import lib_pins, box_extent, TWO_PIN, _xf

SYM = "#800000"; WIRE = "#008000"

def draw(S, path):
    fig = plt.figure(figsize=(23.39, 16.54))
    ax = fig.add_axes([0.005, 0.005, 0.99, 0.99])
    ax.set_xlim(0, 594); ax.set_ylim(420, 0); ax.set_aspect("equal"); ax.axis("off")
    ax.add_patch(Rectangle((5, 5), 584, 410, fc="none", ec=SYM, lw=1))
    for a, b in S.wires:
        ax.plot([a[0], b[0]], [a[1], b[1]], color=WIRE, lw=0.7, solid_capstyle="round")
    for j in S.junctions():
        ax.add_patch(Circle(j, 0.45, color=WIRE))
    for ref, (x, y, o) in S.parts.items():
        p = S.pmap[ref]; sym = p["sym"]; k = SYMBOLS[sym]["kind"]
        if k in TWO_PIN:
            t = _xf(o)
            def L(pts, lw=0.9):
                q = [t(*pp) for pp in pts]
                ax.plot([x + a for a, b in q], [y - b for a, b in q], color=SYM, lw=lw)
            L([(-3.81, 0), (-2.54, 0)]); L([(2.54, 0), (3.81, 0)])
            if k == "R":
                L([(-2.54, 1.016), (2.54, 1.016), (2.54, -1.016), (-2.54, -1.016), (-2.54, 1.016)])
            elif k == "C":
                L([(-2.54, 0), (-0.508, 0)]); L([(0.508, 0), (2.54, 0)])
                L([(-0.508, 1.524), (-0.508, -1.524)], 1.4); L([(0.508, 1.524), (0.508, -1.524)], 1.4)
            elif k == "L":
                pts = [(-2.54 + i * 0.127, 0.6 * abs(math.sin((i * 0.127) / 1.27 * math.pi))) for i in range(41)]
                L(pts)
            elif k in ("D", "LED", "TVS"):
                L([(-2.54, 0), (2.54, 0)])
                L([(1.27, 1.27), (1.27, -1.27), (-1.27, 0), (1.27, 1.27)])
                L([(-1.27, 1.27), (-1.27, -1.27)], 1.3)
                if k == "TVS": L([(-0.762, 1.524), (-1.27, 1.27)]); L([(-1.27, -1.27), (-1.778, -1.524)])
                if k == "LED": L([(-0.3, 1.9), (0.7, 2.9)], 0.6); L([(0.6, 1.9), (1.6, 2.9)], 0.6)
            elif k == "SW":
                L([(-2.54, 0), (-2.0, 0)]); L([(2.0, 0), (2.54, 0)]); L([(-1.8, 0.4), (2.0, 1.6)])
                for cx in (-2.0, 2.0):
                    c = t(cx, 0); ax.add_patch(Circle((x + c[0], y - c[1]), 0.45, fc="white", ec=SYM, lw=0.8))
            if o in ("V", "VR"):
                ax.text(x + 2.1, y - 0.5, ref, fontsize=4.6, weight="bold", va="bottom")
                ax.text(x + 2.1, y + 0.3, p["val"], fontsize=4.0, va="top")
            else:
                ax.text(x, y - 2.0, ref, fontsize=4.6, weight="bold", ha="center", va="bottom")
                ax.text(x, y + 1.9, p["val"], fontsize=4.0, ha="center", va="top")
        elif k == "MH":
            ax.add_patch(Circle((x, y), 1.6, fc="none", ec=SYM)); ax.text(x, y - 2.4, ref, fontsize=4.6, ha="center")
        else:
            x1, y1, x2, y2 = box_extent(sym)
            ax.add_patch(Rectangle((x + x1, y - y1), x2 - x1, y1 - y2, fc="#ffffc0", ec=SYM, lw=1))
            for num, nm, px, py, a, ln in lib_pins(sym, o):
                X0, Y0 = x + px, y - py
                ex = X0 + ln if a == 0 else X0 - ln
                ax.plot([X0, ex], [Y0, Y0], color=SYM, lw=0.8)
                ax.text(ex + (0.6 if a == 0 else -0.6), Y0, nm, fontsize=3.8, va="center", ha="left" if a == 0 else "right")
                ax.text((X0 + ex) / 2, Y0 - 0.35, num, fontsize=3.0, ha="center", color=SYM)
            ax.text(x + x1, y - y1 - 0.9, ref, fontsize=5.2, weight="bold", va="bottom")
            ax.text(x + x1, y - y2 + 0.9, p["val"], fontsize=4.4, va="top")
    for net, (px, py) in S.power:
        if net == "GND":
            ax.plot([px, px], [py, py + 1.27], color=SYM, lw=0.8)
            ax.fill([px - 1.27, px + 1.27, px], [py + 1.27, py + 1.27, py + 2.54], fc="none", ec=SYM, lw=0.8)
        else:
            ax.plot([px, px], [py, py - 1.27], color=SYM, lw=0.8)
            ax.plot([px - 1.0, px + 1.0], [py - 1.27, py - 1.27], color=SYM, lw=1.0)
            ax.text(px, py - 1.6, net, fontsize=4.2, ha="center", va="bottom", color="#c00000")
    for net, (px, py), side in S.labels:
        col = "#006060"
        ax.text(px + (-0.4 if side == "L" else 0.4), py - 0.25, net, fontsize=4.2, ha="right" if side == "L" else "left", va="bottom", color=col)
    for ref, n, (px, py) in S.pin_points():
        if n in NO_CONNECT.get(ref, []):
            ax.plot([px - 0.7, px + 0.7], [py - 0.7, py + 0.7], color="#0000c0", lw=0.7)
            ax.plot([px - 0.7, px + 0.7], [py + 0.7, py - 0.7], color="#0000c0", lw=0.7)
    for t, x, y, size, bold in S.texts:
        ax.text(x, y, t, fontsize=9 if bold else 6, weight="bold" if bold else "normal", va="bottom")
    for i, t in enumerate(SCH_NOTES):
        ax.text(22.86, 355.6 + i * 5.08, t, fontsize=6.5, va="bottom", weight="bold" if i == 0 else "normal")
    ax.text(585, 412, "J1850 VPW to CAN Bridge - rev C - 2026-12-03", ha="right", fontsize=9, weight="bold")
    fig.savefig(path)
    plt.close(fig)
