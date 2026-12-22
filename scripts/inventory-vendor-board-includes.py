#!/usr/bin/env python3
"""Inventory the fetched downstream board sources; not a DTB port."""
import hashlib
import json
import re
from pathlib import Path

root = Path("vendor-reference/arch/arm64/boot/dts")
boards = ("p0-v2", "p0-v2.1", "p1-v2.1", "p2-v2.1", "mp-v2.1")
base = root / "xiaomi/beryllium"
out = Path("out/audit")
out.mkdir(parents=True, exist_ok=True)

def includes(path):
    text = path.read_text()
    text = re.sub(r"/\*.*?\*/|//[^\n]*", "", text, flags=re.S)
    return re.findall(r'^\s*#include\s*["<]([^">]+)[">]', text, re.M)

def inventory(start):
    seen, unresolved = {}, set()
    pending = [start]
    while pending:
        path = pending.pop().resolve()
        name = str(path.relative_to(root.resolve()))
        if name in seen:
            continue
        seen[name] = hashlib.sha256(path.read_bytes()).hexdigest()
        for inc in includes(path):
            candidates = [path.parent / inc, root.resolve() / inc]
            found = next((p.resolve() for p in candidates
                          if p.is_file() and p.resolve().is_relative_to(root.resolve())), None)
            if found:
                pending.append(found)
            else:
                unresolved.add(name + " -> " + inc)
    return seen, sorted(unresolved)

report = {"scope": "Fetched source files only; unresolved includes and conditional preprocessing are not evaluated. Not a hardware port.", "boards": {}}
for board in boards:
    files, missing = inventory(base / ("beryllium-" + board + ".dts"))
    report["boards"][board] = {"files": files, "unresolved_includes": missing}
reference = report["boards"]["mp-v2.1"]["files"]
for board in boards:
    files = report["boards"][board]["files"]
    report["boards"][board]["only_in_board"] = sorted(set(files) - set(reference))
    report["boards"][board]["only_in_mp"] = sorted(set(reference) - set(files))
    report["boards"][board]["changed_vs_mp"] = sorted(k for k in files.keys() & reference.keys() if files[k] != reference[k])
(out / "vendor-board-source-inventory.json").write_text(json.dumps(report, indent=2) + "\n")
for board, data in report["boards"].items():
    print(board, "files:", len(data["files"]), "unresolved:", len(data["unresolved_includes"]))
