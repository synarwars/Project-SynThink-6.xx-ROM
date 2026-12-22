#!/usr/bin/env python3
"""Inventory vendor board sources; this does not port or validate a DTB."""
import hashlib
import json
import re
from pathlib import Path

root = Path("vendor-reference/arch/arm64/boot/dts")
boards = root / "xiaomi/beryllium"
names = ["beryllium-p0-v2.dts", "beryllium-p0-v2.1.dts",
         "beryllium-p1-v2.1.dts", "beryllium-p2-v2.1.dts",
         "beryllium-mp-v2.1.dts"]
report = {}
for name in names:
    path = boards / name
    text = path.read_text()
    ids = re.findall(r'qcom,board-id\s*=\s*<([^>]+)>', text)
    includes = re.findall(r'#include\s*["<]([^">]+)[">]', text)
    report[name] = {"sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                    "board_id": ids, "direct_includes": includes}
    if not ids:
        raise SystemExit(f"Missing explicit board-id in {name}; inspect reference")
# Inventory the board-specific includes separately; these are downstream
# sources, not 6.18-compatible DTSI files. Do not compile them as-is.
include_report = {}
for name in ["beryllium-p0-pinctrl.dtsi", "beryllium-p1-pinctrl.dtsi",
             "beryllium-p2-pinctrl.dtsi", "beryllium-mp-pinctrl.dtsi",
             "beryllium-p0.dtsi", "beryllium-p1.dtsi", "beryllium-p2.dtsi",
             "beryllium-mp.dtsi", "beryllium-audio-overlay.dtsi"]:
    path = boards / name
    data = path.read_bytes()
    text = data.decode("utf-8")
    include_report[name] = {
        "sha256": hashlib.sha256(data).hexdigest(),
        "bytes": len(data),
        "direct_includes": re.findall(r'#include\s*["<]([^">]+)[">]', text),
    }
report["board_specific_includes"] = include_report

# Walk the fetched subset; unresolved includes are not proof of missing hardware.
include_pattern = re.compile(r'^\s*#include\s*["<]([^">]+)[">]', re.MULTILINE)
def walk(start):
    visited, unresolved = set(), set()
    pending = [boards / start]
    while pending:
        path = pending.pop()
        if path in visited:
            continue
        visited.add(path)
        for name in include_pattern.findall(path.read_text()):
            candidates = [(path.parent / name).resolve(), (root / name).resolve(), (root / "include" / name).resolve()]
            found = next((p for p in candidates if p.is_relative_to(root.resolve()) and p.is_file()), None)
            if found is None:
                unresolved.add(name)
            else:
                pending.append(found)
    return {"available_files": sorted(str(p.resolve().relative_to(root.resolve())) for p in visited),
            "unresolved_in_reference_subset": sorted(unresolved)}
report["include_closure"] = {name: walk(name) for name in names}

out = Path("out/audit/vendor-reference.json")
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(report, indent=2) + "\n")
print(out.read_text())
