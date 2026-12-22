#!/usr/bin/env python3
"""Compare vendor panel power entries with the experimental DTB supply names.
This is a source inventory, not a power sequencing or electrical validation.
"""
from pathlib import Path
import re
import json

source = Path("vendor-reference/arch/arm64/boot/dts/xiaomi/common/xiaomi-common-sde-display.dtsi").read_text()
source = re.sub(r"/\*.*?\*/|//[^\n]*", "", source, flags=re.S)
out = Path("out/audit/panel-power")
out.mkdir(parents=True, exist_ok=True)
report = ["Vendor source inventory; no electrical or boot validation."]
structured = {}
for label in ("dsi_nt36672a_panel_pwr_supply", "dsi_ft8719_panel_pwr_supply"):
    match = re.search(r"\b" + label + r":\s*" + label + r"\s*\{", source)
    if not match:
        raise SystemExit("Missing vendor supply table: " + label)
    depth, end = 1, match.end()
    while end < len(source) and depth:
        depth += (source[end] == "{") - (source[end] == "}")
        end += 1
    if depth:
        raise SystemExit("Unterminated vendor supply table: " + label)
    entries = re.findall(r"qcom,panel-supply-entry@([0-9a-f]+)\s*\{([^{}]*)\};", source[match.end():end-1])
    if len(entries) != 3:
        raise SystemExit("Unexpected supply entry count: " + label)
    report.append("[" + label + "]")
    names = []
    structured[label] = []
    for unit, body in entries:
        name = re.search(r'qcom,supply-name\s*=\s*"([^"]+)"\s*;', body)
        if not name:
            raise SystemExit("Missing supply name")
        names.append(name.group(1))
        report.append("entry@" + unit + ": " + name.group(1))
        entry = {"unit_address": unit, "name": name.group(1), "properties": {}}
        structured[label].append(entry)
        for prop, value in re.findall(r"(qcom,supply-[\w-]+)\s*=\s*<([^>]+)>\s*;", body):
            report.append("  " + prop + " = <" + value + ">")
            cells = value.split()
            if not all(re.fullmatch(r"(?:0x[0-9a-fA-F]+|[0-9]+)", cell) for cell in cells):
                raise SystemExit("Non-numeric supply property: " + prop)
            entry["properties"][prop] = [int(cell, 16 if cell.startswith("0x") else 10) for cell in cells]
    if names != ["vddio", "lab", "ibb"]:
        raise SystemExit("Unexpected vendor supply order: " + str(names))
report += ["Upstream panel binding names: vddio, vddpos, vddneg.",
           "Vendor lab/ibb names are not upstream phandles; verify regulator providers.",
           "Vendor delay properties are not automatically implemented by upstream panel drivers.",
           "No change to rail voltages or panel power sequencing was made."]
(out / "vendor-panel-power.txt").write_text("\n".join(report) + "\n")
(out / "vendor-panel-power.json").write_text(json.dumps(structured, indent=2) + "\n")
print("\n".join(report))
