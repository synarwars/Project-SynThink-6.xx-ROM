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

# Compare root declarations without treating identical board IDs as identical hardware.
# This is source-level evidence only: no preprocessor or binding validation.
def root_properties(path):
    text = path.read_text()
    result = {}
    for prop in ("model", "compatible", "qcom,board-id", "qcom,msm-id", "qcom,pmic-id"):
        match = re.search(r"(?m)^\s*" + re.escape(prop) + r"\s*=\s*([^;]+);", text)
        result[prop] = match.group(1).strip() if match else None
    for required in ("model", "compatible", "qcom,board-id"):
        if result[required] is None:
            raise SystemExit(f"Missing root property {required} in {path}")
    return result

report["root_properties"] = {name: root_properties(boards / name) for name in names}
report["shared_board_ids"] = {}
for name in names:
    key = str(report["root_properties"][name]["qcom,board-id"])
    report["shared_board_ids"].setdefault(key, []).append(name)
report["shared_board_ids"] = {key: group for key, group in report["shared_board_ids"].items() if len(group) > 1}
report["selection_warning"] = (
    "Root properties are not the complete bootloader match tuple. "
    "Do not select by board-id alone; inspect inherited properties and bootloader behavior."
)
# P0 v2 and v2.1 share board files but differ in the SoC revision include.
report["p0_revision_comparison"] = {
    "v2_only_includes": sorted(set(report[names[0]]["direct_includes"]) - set(report[names[1]]["direct_includes"])),
    "v2_1_only_includes": sorted(set(report[names[1]]["direct_includes"]) - set(report[names[0]]["direct_includes"])),
}

# Verify inheritance in the pinned vendor sources. This is not a 6.18 port.
inheritance = {}
for child, parent in [("p1", "p0"), ("p2", "p1"), ("mp", "p2")]:
    for suffix in (".dtsi", "-pinctrl.dtsi"):
        child_name = f"beryllium-{child}{suffix}"
        parent_name = f"beryllium-{parent}{suffix}"
        includes = include_pattern.findall((boards / child_name).read_text())
        if parent_name not in includes:
            raise SystemExit(f"Unexpected inheritance: {child_name}")
        inheritance[child_name] = parent_name
report["board_inheritance"] = inheritance

# Resolve the inherited board and pinctrl files in vendor include order.
# This is a source-level comparison, not a preprocessed DTB equivalence test.
def board_chain(name, active=None):
    active = set() if active is None else active
    if name in active:
        raise SystemExit(f"Board include cycle: {name}")
    path = boards / name
    if not path.is_file():
        raise SystemExit(f"Missing board include: {name}")
    active = active | {name}
    parents = [n for n in include_pattern.findall(path.read_text())
               if re.fullmatch(r"beryllium-(p0|p1|p2|mp)(-pinctrl)?\\.dtsi", n)]
    chain = []
    for parent in parents:
        chain.extend(board_chain(parent, active))
    chain.append(name)
    return chain

effective = {}
for name in names:
    direct = report[name]["direct_includes"]
    chains = {}
    for kind in ("board", "pinctrl"):
        matches = [n for n in direct if re.fullmatch(
            r"beryllium-(p0|p1|p2|mp)" + ("-pinctrl" if kind == "pinctrl" else "") + r"\\.dtsi", n)]
        if len(matches) != 1:
            raise SystemExit(f"Unexpected {kind} include in {name}: {matches}")
        chains[kind] = board_chain(matches[0])
    effective[name] = chains
report["effective_board_source_chains"] = effective
report["board_source_chain_warning"] = (
    "Identical source chains do not imply identical SoC revision, hardware or "
    "compiled DTBs. Other includes and preprocessor conditions are not resolved."
)

out = Path("out/audit/vendor-reference.json")
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(report, indent=2) + "\n")
print(out.read_text())
