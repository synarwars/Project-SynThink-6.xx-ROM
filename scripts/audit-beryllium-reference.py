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
    ids = re.findall(r'qcom,board-id\\s*=\\s*<([^>]+)>', text)
    includes = re.findall(r'#include\\s*["<]([^">]+)[">]', text)
    report[name] = {"sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                    "board_id": ids, "direct_includes": includes}
    if not ids:
        raise SystemExit(f"Missing explicit board-id in {name}; inspect reference")
out = Path("out/audit/vendor-reference.json")
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(report, indent=2) + "\n")
print(out.read_text())
