#!/usr/bin/env python3
"""SPICE check of the CAN/VPW wake-up path.

Netlist follows transceivers.kicad_sch (wake comparator, D14 OR, Q7 CAN
wake). J1850_BUS is an ideal source at 0 V (passive) or 7 V (active).
7 V stands in for another node driving the bus; 8V0 is off while this
board is asleep, so this node's own driver is not in the netlist.

R53/R54/R55 divide the bus, R56/R57 and C33 make the 0.579 V reference,
C32 bypasses U13. A behavioral source stands in for U13 (TLV3691): pin 4
goes high once the bus is above 0.579 * 670/100 = 3.88 V. D14 ORs that
output onto BUS_WAKE. Q7 pulls BUS_WAKE high while CAN_RX is low. R65
and C35 hold the node. ESP32 IO34 and STM32 PB1 are treated as open.

The run steps CAN_RX and the bus through every high/low pair, lets C35
discharge, then pulses CAN_RX while the bus goes active and back to
passive. That last stretch is CAN awake while VPW changes: RXD low
already holds BUS_WAKE, and U13 going low cannot pull it back down.

Requires ngspice. Writes tests/wake_up_waveforms.png.
"""

import os
import subprocess
import tempfile
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
OUT = HERE / "wake_up_waveforms.png"

# J1850 VPW levels used as the bus stimulus. Passive is this node's
# R29 pull-down with nobody driving. Active is a nominal dominant.
BUS_PASSIVE = 0.0
BUS_ACTIVE = 7.0
WAKE_TRIP = 3.88  # 0.579 V * (470k+100k+100k) / 100k

# Static windows, seconds. Edges are 0.1 us.
# (t_start, t_end, can_rx, j1850_bus, title)
STATIC = [
    (0.000, 0.025, 3.3, BUS_PASSIVE, "CAN high\nbus passive"),
    (0.025, 0.050, 3.3, BUS_ACTIVE, "CAN high\nbus active"),
    (0.050, 0.075, 0.0, BUS_PASSIVE, "CAN low\nbus passive"),
    (0.075, 0.100, 0.0, BUS_ACTIVE, "CAN low\nbus active"),
    (0.100, 0.140, 3.3, BUS_PASSIVE, "both idle\nC35 discharges"),
]
# After 140 ms, CAN_RX pulses and the bus steps active in the middle.
BURST_START = 0.140
BURST_END = 0.162
BUS_BURST_HIGH = (0.148, 0.154)
BIT = 200e-6  # stretched so a dominant and the following recessive both show


def pwl(events):
    """events are (time, value) with strictly increasing time. Hold each value until the next."""
    pts = []
    for i, (t, v) in enumerate(events):
        pts.append((t, v))
        if i + 1 < len(events):
            pts.append((events[i + 1][0] - 1e-7, v))
    return " ".join(f"{t:.9g} {v:.4g}" for t, v in pts)


def can_events():
    ev = [(t0, can) for t0, _t1, can, _bus, _title in STATIC]
    t = BURST_START
    low = True
    while t < BURST_END - 1e-9:
        ev.append((t, 0.0 if low else 3.3))
        t += BIT
        low = not low
    ev.append((BURST_END, 3.3))
    return ev


def bus_events():
    ev = [(t0, vbus) for t0, _t1, _can, vbus, _title in STATIC]
    ev.append((BUS_BURST_HIGH[0], BUS_ACTIVE))
    ev.append((BUS_BURST_HIGH[1], BUS_PASSIVE))
    ev.append((BURST_END, BUS_PASSIVE))
    return ev


NETLIST = """
* CAN / VPW wake-up path from transceivers.kicad_sch.
* Nodes: j1850=J1850_BUS, canrx=CAN_RX, vpw=VPW_BUS_WAKE, bus=BUS_WAKE,
*        can_wake_b=CAN_WAKE_B, vcc=+3V3.
Vcc vcc 0 DC 3.3
Vcan canrx 0 PWL({can})
Vbus j1850 0 PWL({j1850})
* Bus divider: R53 470k, R54 100k, R55 100k.
R53 j1850 wake_div 470k
R54 wake_div wake_in 100k
R55 wake_in 0 100k
* Reference: R56 470k, R57 100k, C33 100n (0.579 V).
R56 vcc wake_ref 470k
R57 wake_ref 0 100k
C33 wake_ref 0 100n
* U13 TLV3691: IN+ WAKE_IN, IN- WAKE_REF, OUT VPW_BUS_WAKE, V+ +3V3, GND.
* Behavioral stand-in (push-pull). 200 R is the model, not a board part.
C32 vcc 0 100n
Bcmp cmp_src 0 V = 3.3 * u(v(wake_in) - v(wake_ref))
Rcmp cmp_src vpw 200
* D14 1N4148W: anode (pin 2) on VPW_BUS_WAKE, cathode (pin 1) on BUS_WAKE.
D14 vpw bus D1N4148
R65 bus 0 100k
C35 bus 0 100n
* Q7 MMBT3906: pin 1 B = CAN_WAKE_B, pin 2 E = +3V3, pin 3 C = BUS_WAKE.
Q7 bus can_wake_b vcc MMBT3906
R64 canrx can_wake_b 10k
R66 vcc can_wake_b 100k
.model D1N4148 D(Is=2.52n Rs=0.568 N=1.752 Cjo=4p M=0.4 tt=20n)
.model MMBT3906 PNP(Is=1.4f Bf=180 Vaf=20 Rc=2 Re=0.5 Rb=10)
.tran 5u {stop}
.control
set filetype=ascii
run
wrdata {data} v(j1850) v(vpw) v(bus) v(canrx)
quit
.endc
.end
"""


def run_spice(data_path):
    cir = NETLIST.format(
        can=pwl(can_events()),
        j1850=pwl(bus_events()),
        stop=f"{BURST_END + 1e-3:.6g}",
        data=data_path,
    )
    with tempfile.TemporaryDirectory() as tmp:
        cir_path = Path(tmp) / "wake.cir"
        cir_path.write_text(cir)
        log = subprocess.run(
            ["ngspice", "-b", str(cir_path)],
            check=False, capture_output=True, text=True,
        )
        if log.returncode != 0 or not data_path.exists():
            raise SystemExit(log.stdout[-4000:] + "\n" + log.stderr[-2000:])


def load(path):
    # wrdata writes time, value, time, value, ... for each vector
    rows = []
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line[0] in "*#":
            continue
        rows.append([float(x) for x in line.split()])
    cols = list(zip(*rows))
    # columns: t, j1850, t, vpw, t, bus, t, can
    return cols[0], cols[1], cols[3], cols[5], cols[7]


def window_level(t, v, t0, t1):
    sample = [vv for tt, vv in zip(t, v) if t1 - 0.002 <= tt <= t1 - 0.0002]
    return sum(sample) / len(sample)


def slice_ms(t, v, t_lo, t_hi):
    pts = [(tt * 1e3, vv) for tt, vv in zip(t, v) if t_lo <= tt <= t_hi]
    return [p[0] for p in pts], [p[1] for p in pts]


def style_row(ax, t_lo, t_hi, last, ylim):
    ax.set_xlim(t_lo * 1e3, t_hi * 1e3)
    ax.set_ylim(*ylim)
    ax.grid(True, alpha=0.3)
    ax.tick_params(labelbottom=last)
    if last:
        ax.set_xlabel("ms")


def main():
    data = HERE / "wake_up_tran.txt"
    run_spice(data)
    t, j1850, vpw, bus, can = load(data)

    print(f"{'window':<28} {'J1850':>8} {'CAN_RX':>8} {'U13 pin4':>10} {'BUS_WAKE':>10}")
    for t0, t1, _can_v, _bus_v, title in STATIC:
        title_1 = title.replace("\n", " ")
        print(f"{title_1:<28} {window_level(t, j1850, t0, t1):8.3f} "
              f"{window_level(t, can, t0, t1):8.3f} "
              f"{window_level(t, vpw, t0, t1):10.3f} {window_level(t, bus, t0, t1):10.3f}")

    traces = [
        ("J1850_BUS", j1850, "#6a3d9a", (-0.4, 9.6)),
        ("CAN_RX", can, "#1f4e79", (-0.35, 4.15)),
        ("U13 pin 4 (VPW_BUS_WAKE)", vpw, "#b85c38", (-0.35, 4.15)),
        ("BUS_WAKE", bus, "#1b7f4e", (-0.35, 4.15)),
    ]
    fig, axes = plt.subplots(8, 1, figsize=(11, 16))
    for i in (1, 2, 3):
        axes[i].sharex(axes[0])
    for i in (5, 6, 7):
        axes[i].sharex(axes[4])

    for ax, (name, series, color, ylim) in zip(axes[:4], traces):
        xs, ys = slice_ms(t, series, 0, 0.140)
        ax.plot(xs, ys, color=color, lw=1.4)
        ax.set_ylabel(name, fontsize=8)
        for t0, t1, _c, _v, title in STATIC:
            ax.axvspan(t0 * 1e3, t1 * 1e3, color="#000", alpha=0.035)
        style_row(ax, 0, 0.140, ax is axes[3], ylim)
        if name == "J1850_BUS":
            ax.axhline(WAKE_TRIP, color="#888", ls="--", lw=0.8)
            ax.text(2, WAKE_TRIP + 0.25, "wake trip  3.88 V", color="#666", fontsize=8)
        if name == "BUS_WAKE":
            ax.axhline(2.475, color="#888", ls="--", lw=0.8)
            ax.text(2, 2.62, "ESP32 VIH  2.48 V", color="#666", fontsize=8)
    for t0, t1, _c, _v, title in STATIC:
        axes[0].text((t0 + t1) * 0.5e3, 7.35, title, ha="center", va="bottom", fontsize=7.5)
    axes[0].set_title("Every CAN_RX / J1850 bus combination")

    for ax, (name, series, color, ylim) in zip(axes[4:], traces):
        xs, ys = slice_ms(t, series, BURST_START, BURST_END)
        ax.plot(xs, ys, color=color, lw=1.2)
        ax.set_ylabel(name, fontsize=8)
        ax.axvspan(BUS_BURST_HIGH[0] * 1e3, BUS_BURST_HIGH[1] * 1e3, color="#6a3d9a", alpha=0.12)
        style_row(ax, BURST_START, BURST_END, ax is axes[7], ylim)
        if name == "J1850_BUS":
            ax.axhline(WAKE_TRIP, color="#888", ls="--", lw=0.8)
            ax.text(BUS_BURST_HIGH[0] * 1e3 + 0.15, 7.35, "bus active",
                    color="#6a3d9a", fontsize=8, va="bottom")
        if name == "BUS_WAKE":
            ax.axhline(2.475, color="#888", ls="--", lw=0.8)
    axes[4].set_title("CAN awake (RXD pulsing low) while the VPW bus goes active, then passive")

    fig.tight_layout()
    fig.savefig(OUT, dpi=140)
    data.unlink(missing_ok=True)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
