#!/usr/bin/env python3
"""Check compiled Beryllium DTBs against the upstream later-firmware XBL reservation.
This is a static check, not proof of bootloader or hardware compatibility.
"""
import json
import subprocess
from pathlib import Path

base = Path("out/arch/arm64/boot/dts/qcom")
files = sorted(base.glob("sdm845-xiaomi-beryllium-*.dtb")) + sorted(base.glob("sdm845-beryllium-*.dtb"))
if len(files) != 15:
    raise SystemExit(f"Expected 15 native five-board/panel DTBs, got {len(files)}")

def read(dtb, node, prop):
    return subprocess.check_output(["fdtget", "-t", "x", str(dtb), node, prop], text=True).split()

def props(dtb, node):
    return subprocess.check_output(["fdtget", "-p", str(dtb), node], text=True).splitlines()

report = {}
for dtb in files:
    node = "/reserved-memory/xbl-mem@85d00000"
    reg = [int(x, 16) for x in read(dtb, node, "reg")]
    if reg != [0, 0x85d00000, 0, 0x200000] or "no-map" not in props(dtb, node):
        raise SystemExit(f"{dtb.name}: unexpected XBL reservation")
    report[dtb.name] = {"reg_cells": reg, "no_map": True}
out = Path("out/audit/xbl-reservation.json")
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps({"scope": "later-firmware XBL reservation only; not boot validation", "trees": report}, indent=2) + "\n")
print(out.read_text())
