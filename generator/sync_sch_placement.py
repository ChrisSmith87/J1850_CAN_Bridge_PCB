#!/usr/bin/env python3
"""Copy schematic symbol positions from the saved KiCad sheets into design.py.

The wired .kicad_sch files are the source of truth. Rearrange parts in KiCad,
save, then run:

    python generator/sync_sch_placement.py

Power flags (#PWR…) are skipped. Wires, labels, and junctions are not stored
in design.py — only each BOM part's (x, y) and non-zero rotation.
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DESIGN = Path(__file__).resolve().parent / "design.py"
SHEETS = [
    ROOT / "power.kicad_sch",
    ROOT / "transceivers.kicad_sch",
    ROOT / "mcus.kicad_sch",
    ROOT / "J1850_CAN_Bridge.kicad_sch",
]

SCH_START = "# ------------------------------------------------------------------ schematic placement"
SCH_END = "SCH_TEXT = ["


def parse_sexp(txt: str):
    tok = re.findall(r'"(?:\\.|[^"\\])*"|\(|\)|[^\s()"]+', txt)
    st: list = [[]]
    for t in tok:
        if t == "(":
            st.append([])
        elif t == ")":
            if len(st) == 1:
                raise ValueError("unbalanced )")
            x = st.pop()
            st[-1].append(x)
        else:
            st[-1].append(t)
    if len(st) != 1 or len(st[0]) != 1:
        raise ValueError("unbalanced sexp")
    return st[0][0]


def _atom(v) -> str:
    if isinstance(v, str):
        return v[1:-1] if len(v) >= 2 and v[0] == '"' else v
    return str(v)


def _item(node, name: str):
    for ch in node:
        if isinstance(ch, list) and ch and ch[0] == name:
            return ch
    return None


def _prop(node, name: str):
    for ch in node:
        if isinstance(ch, list) and ch[:2] == ["property", f'"{name}"']:
            return _atom(ch[2]) if len(ch) > 2 else ""
    return None


def fmt_num(x: float) -> str:
    x = round(float(x), 2)
    s = f"{x:.2f}".rstrip("0").rstrip(".")
    return s if s else "0"


def fmt_pos(x: float, y: float, rot: float) -> str:
    rot = (float(rot) % 360.0)
    if rot == 0:
        return f"({fmt_num(x)}, {fmt_num(y)})"
    return f"({fmt_num(x)}, {fmt_num(y)}, {fmt_num(rot)})"


def ref_key(ref: str):
    m = re.match(r"([A-Za-z]+)(\d+)$", ref)
    if m:
        return (m.group(1), int(m.group(2)))
    return (ref, 0)


def extract_sheet(path: Path) -> dict[str, tuple]:
    """Return {ref: (x, y, rot)} for instance symbols on one sheet."""
    tree = parse_sexp(path.read_text())
    out = {}
    for node in tree:
        if not (isinstance(node, list) and node and node[0] == "symbol"):
            continue
        if not _item(node, "lib_id"):
            continue  # library definition, not a placed instance
        ref = _prop(node, "Reference")
        if not ref or ref.startswith("#"):
            continue
        at = _item(node, "at")
        if not at or len(at) < 3:
            continue
        x, y = float(at[1]), float(at[2])
        rot = float(at[3]) if len(at) > 3 else 0.0
        if ref in out:
            raise SystemExit(f"duplicate reference {ref} in {path.name}")
        out[ref] = (x, y, rot)
    return out


def collect(sheets: list[Path]) -> tuple[dict[str, tuple], dict[str, str]]:
    placed, sheet_of = {}, {}
    for path in sheets:
        if not path.is_file():
            continue
        for ref, pos in extract_sheet(path).items():
            if ref in placed:
                raise SystemExit(
                    f"duplicate reference {ref} in {sheet_of[ref]} and {path.name}"
                )
            placed[ref] = pos
            sheet_of[ref] = path.name
    return placed, sheet_of


def known_refs() -> list[str]:
    sys.path.insert(0, str(DESIGN.parent))
    import design  # noqa: WPS433 — local generator module
    return [p["ref"] for p in design.P]


def render_sch_block(placed: dict[str, tuple], sheet_of: dict[str, str], refs: list[str]) -> str:
    by_sheet = defaultdict(list)
    for ref in refs:
        by_sheet[sheet_of[ref]].append(ref)
    lines = [
        "# ------------------------------------------------------------------ schematic placement (mm)",
        "# Regenerated from the saved .kicad_sch files. Rearrange in KiCad, save, then:",
        "#   python generator/sync_sch_placement.py",
        "def _col(x, y0, refs, dy=10.16):",
        '    return {r: (x, round(y0 + i * dy, 2)) for i, r in enumerate(refs)}',
        "SCH = {",
    ]
    first_sheet = True
    for sheet in [p.name for p in SHEETS if p.name in by_sheet]:
        if not first_sheet:
            lines.append("")
        first_sheet = False
        lines.append(f"    # {sheet}")
        group = sorted(by_sheet[sheet], key=lambda r: (placed[r][1], placed[r][0], ref_key(r)))
        for ref in group:
            x, y, rot = placed[ref]
            lines.append(f'    "{ref}": {fmt_pos(x, y, rot)},')
    lines.append("}")
    return "\n".join(lines) + "\n"


def replace_sch_block(src: str, new_block: str) -> str:
    start = src.find(SCH_START)
    end = src.find(SCH_END)
    if start < 0 or end < 0 or end <= start:
        raise SystemExit("could not find SCH block markers in design.py")
    return src[:start] + new_block + "\n" + src[end:]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument(
        "--dry-run",
        action="store_true",
        help="print the new SCH block and a change summary; do not write design.py",
    )
    args = ap.parse_args()

    placed, sheet_of = collect(SHEETS)
    refs = known_refs()
    missing = [r for r in refs if r not in placed]
    extra = sorted(r for r in placed if r not in set(refs))
    if missing:
        print("parts in design.py not found on any sheet:", ", ".join(missing), file=sys.stderr)
    if extra:
        print("symbols on sheets but not in design.py (ignored):", ", ".join(extra), file=sys.stderr)

    found = [r for r in refs if r in placed]
    block = render_sch_block(placed, sheet_of, found)

    sys.path.insert(0, str(DESIGN.parent))
    import design  # noqa: WPS433
    old = design.SCH
    moved = []
    for r in found:
        x, y, rot = placed[r]
        prev = old.get(r)
        if prev is None:
            moved.append(f"  {r}: (new) -> {fmt_pos(x, y, rot)}")
            continue
        px, py = prev[0], prev[1]
        prot = prev[2] if len(prev) > 2 else 0
        if (round(px, 2), round(py, 2), round(float(prot) % 360, 2)) != (
            round(x, 2), round(y, 2), round(rot % 360, 2)
        ):
            moved.append(f"  {r}: {prev} -> {fmt_pos(x, y, rot)}")

    print(f"{len(found)} parts from schematic, {len(moved)} position/rotation change(s)")
    if moved:
        print("\n".join(moved[:40]))
        if len(moved) > 40:
            print(f"  … {len(moved) - 40} more")

    if args.dry_run:
        print()
        print(block, end="")
        return 1 if missing else 0

    if missing:
        print("refusing to write design.py until every design.P ref is on a sheet", file=sys.stderr)
        return 1

    DESIGN.write_text(replace_sch_block(DESIGN.read_text(), block))
    print(f"wrote {DESIGN.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
