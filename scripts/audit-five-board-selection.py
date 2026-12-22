#!/usr/bin/env python3
"""Check experimental DTB board IDs against pinned vendor source, not boot readiness."""
from pathlib import Path
import json
import re
import subprocess

boards = ("p0-v2", "p0-v2.1", "p1-v2.1", "p2-v2.1", "mp-v2.1")
panels = ("ebbg", "tianma")
vendor = Path("vendor-reference/arch/arm64/boot/dts/xiaomi/beryllium")
dtbs = Path("out/arch/arm64/boot/dts/qcom")
out = Path("out/audit")
out.mkdir(parents=True, exist_ok=True)
report = {"scope": "Board ID and source include comparison only; no hardware validation.", "boards": {}}
errors = []
for board in boards:
    source = (vendor / f"beryllium-{board}.dts").read_text()
    source = re.sub(r"/\*.*?\*/|//[^\n]*", "", source, flags=re.S)
    ids = re.search(r"qcom,board-id\s*=\s*<([^>]+)>\s*;", source)
    if not ids:
        raise SystemExit(f"Missing vendor board ID: {board}")
    expected = [int(x, 0) for x in ids.group(1).split()]
    includes = re.findall(r'#include\s+"([^"]+)"', source)
    entry = {"vendor_board_id": expected, "vendor_includes": includes, "panels": {}}
    for panel in panels:
        dtb = dtbs / f"sdm845-beryllium-experimental-{board}-{panel}.dtb"
        raw = subprocess.check_output(["fdtget", "-t", "x", str(dtb), "/", "qcom,board-id"], text=True)
        actual = [int(x, 16) for x in raw.split()]
        entry["panels"][panel] = {"board_id": actual, "matches_vendor": actual == expected}
        if actual != expected:
            errors.append(f"{board}/{panel}: {actual} != {expected}")
    report["boards"][board] = entry
report["errors"] = errors
(out / "five-board-selection.json").write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps(report, indent=2))
if errors:
    raise SystemExit("Board ID mismatch: " + "; ".join(errors))
