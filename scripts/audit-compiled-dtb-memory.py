#!/usr/bin/env python3
"""Inspect built DTBs without assuming board-id is a complete boot selector."""
import json
import subprocess
from pathlib import Path

def get(dtb, node, prop, kind="x"):
    p = subprocess.run(["fdtget", "-t", kind, str(dtb), node, prop],
                       text=True, capture_output=True)
    return p.stdout.strip() if p.returncode == 0 else None

def children(dtb, node):
    p = subprocess.run(["fdtget", "-l", str(dtb), node], text=True, capture_output=True)
    return p.stdout.splitlines() if p.returncode == 0 else []

def cells(value):
    return [int(v, 16) for v in value.split()] if value else []

def number(values):
    n = 0
    for v in values:
        n = (n << 32) | v
    return n

base = Path("out/arch/arm64/boot/dts/qcom")
files = sorted(base.glob("sdm845-xiaomi-beryllium-*.dtb")) + sorted(base.glob("sdm845-beryllium-*.dtb"))
if not files:
    raise SystemExit("No Beryllium DTBs found")
report = {"warning": "Compiled tree inventory only; not a bootloader match or hardware validation.", "trees": {}}
for dtb in files:
    root = {p: get(dtb, "/", p, "s") for p in ("model", "compatible")}
    root.update({p: get(dtb, "/", p) for p in ("qcom,board-id", "qcom,msm-id", "qcom,pmic-id")})
    ac = cells(get(dtb, "/reserved-memory", "#address-cells"))
    sc = cells(get(dtb, "/reserved-memory", "#size-cells"))
    regions = []
    if len(ac) == len(sc) == 1 and 0 < ac[0] <= 4 and 0 < sc[0] <= 4:
        a, s = ac[0], sc[0]
        for child in children(dtb, "/reserved-memory"):
            node = "/reserved-memory/" + child
            reg = cells(get(dtb, node, "reg"))
            if not reg or len(reg) % (a + s):
                continue
            for i in range(0, len(reg), a + s):
                start = number(reg[i:i+a])
                size = number(reg[i+a:i+a+s])
                regions.append({"node": child, "start": hex(start), "size": hex(size),
                                "end_exclusive": hex(start + size)})
    if not ac or not sc:
        raise SystemExit(f"Missing reserved-memory cell sizes: {dtb}")
    if not regions:
        raise SystemExit(f"No static reserved-memory regions decoded: {dtb}")
    overlaps = []
    for i, x in enumerate(regions):
        for y in regions[i+1:]:
            if max(int(x["start"], 16), int(y["start"], 16)) < min(int(x["end_exclusive"], 16), int(y["end_exclusive"], 16)):
                overlaps.append([x["node"], y["node"]])
    # Check the XBL range against every other static reservation. Report
    # overlaps rather than assuming all overlapping reservations are invalid.
    xbl_start, xbl_end = 0x85d00000, 0x85f00000
    xbl_conflicts = [r["node"] for r in regions
                     if r["node"] != "xbl-mem@85d00000"
                     and max(xbl_start, int(r["start"], 16)) < min(xbl_end, int(r["end_exclusive"], 16))]
    report["trees"][dtb.name] = {"xbl_static_overlap_candidates": xbl_conflicts,
                                  "root": root, "reserved_memory": regions,
                                  "overlapping_ranges": overlaps,
                                  "reserved_memory_cells": {"address": ac, "size": sc}}
# Compare only the properties visible in the compiled root. A collision is
# a warning, not proof that the bootloader cannot distinguish the trees.
groups = {}
for name, tree in report["trees"].items():
    root = tree["root"]
    key = tuple(root.get(p) for p in ("qcom,board-id", "qcom,msm-id", "qcom,pmic-id"))
    groups.setdefault(key, []).append(name)
report["shared_root_match_properties"] = [
    {"board_id": key[0], "msm_id": key[1], "pmic_id": key[2], "trees": names}
    for key, names in groups.items() if len(names) > 1
]
report["matching_warning"] = (
    "These are raw root-property comparisons only. Missing properties are "
    "not wildcards; bootloader selection and board compatibility remain unverified."
)
out = Path("out/audit/compiled-dtb-memory.json")
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(report, indent=2) + "\n")
print(out.read_text())
