#!/usr/bin/env python3
"""Compare compiled candidates per panel; raw cells may include phandles."""
import json
import subprocess
from pathlib import Path

base = Path("out/arch/arm64/boot/dts/qcom")
boards = ("p0-v2", "p0-v2.1", "p1-v2.1", "p2-v2.1", "mp-v2.1")
metadata = {("/", "model"), ("/", "qcom,board-id"), ("/", "qcom,msm-id")}

def get(*args):
    return subprocess.check_output(["fdtget", *map(str, args)], text=True).split()

def snapshot(path):
    result = {}
    def walk(node):
        for prop in get("-p", path, node):
            if (node, prop) in metadata:
                continue
            # Raw byte values preserve strings, cells and boolean properties.
            result[(node, prop)] = get("-t", "bx", path, node, prop)
        for child in get("-l", path, node):
            walk(node.rstrip("/") + "/" + child)
    walk("/")
    return result

report = {"warning": "Raw property comparison only; phandles can differ. Equal trees do not establish hardware compatibility.", "panels": {}}
for panel in ("ebbg", "tianma"):
    trees = {board: snapshot(base / f"sdm845-beryllium-experimental-{board}-{panel}.dtb") for board in boards}
    ref = trees["mp-v2.1"]
    entries = {}
    for board, tree in trees.items():
        differences = []
        for node, prop in sorted(set(ref) | set(tree)):
            if ref.get((node, prop)) != tree.get((node, prop)):
                differences.append({"node": node, "property": prop, "mp": ref.get((node, prop)), "candidate": tree.get((node, prop))})
        entries[board] = {"differences_from_mp": differences, "non_metadata_difference_count": len(differences)}
    report["panels"][panel] = entries
dest = Path("out/audit/five-board-comparison.json")
dest.parent.mkdir(parents=True, exist_ok=True)
dest.write_text(json.dumps(report, indent=2) + "\n")
for panel, entries in report["panels"].items():
    for board, entry in entries.items():
        print(panel, board, "raw differences from MP:", entry["non_metadata_difference_count"])
