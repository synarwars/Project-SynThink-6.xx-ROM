#!/usr/bin/env python3
"""Compare decompiled candidate trees, excluding root selection metadata."""
import difflib
import json
import re
import subprocess
from pathlib import Path

base = Path("out/arch/arm64/boot/dts/qcom")
boards = ("p0-v2", "p0-v2.1", "p1-v2.1", "p2-v2.1", "mp-v2.1")
def source(path):
    text = subprocess.check_output(["dtc", "-I", "dtb", "-O", "dts", str(path)],
                                   text=True, stderr=subprocess.DEVNULL)
    # Only remove the three root properties, not similarly named child properties.
    lines = text.splitlines()
    depth = 0
    result = []
    for line in lines:
        stripped = line.strip()
        if depth == 1 and re.match(r'(model|qcom,board-id|qcom,msm-id)\\s*=', stripped):
            continue
        result.append(line)
        depth += line.count("{") - line.count("}")
    return result

report = {"warning": "Textual comparison; phandles may differ. Not hardware validation.", "panels": {}}
dest = Path("out/audit/five-board-diffs")
dest.mkdir(parents=True, exist_ok=True)
for panel in ("ebbg", "tianma"):
    trees = {board: source(base / f"sdm845-beryllium-experimental-{board}-{panel}.dtb") for board in boards}
    ref = trees["mp-v2.1"]
    entries = {}
    for board, tree in trees.items():
        diff = list(difflib.unified_diff(ref, tree, fromfile="mp-v2.1", tofile=board, lineterm=""))
        (dest / f"{board}-{panel}.diff").write_text("\n".join(diff) + ("\n" if diff else ""))
        entries[board] = {"identical_to_mp_except_metadata": not diff, "diff_lines": len(diff)}
    report["panels"][panel] = entries
(dest.parent / "five-board-comparison.json").write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps(report, indent=2))
