#!/usr/bin/env python3
"""Inventory downstream SoC revision differences for the five candidate boards.
Source-level evidence only; does not validate upstream driver compatibility.
"""
from pathlib import Path
import hashlib
import json
import re

base = Path("vendor-reference/arch/arm64/boot/dts/qcom")
files = {rev: (base / ("sdm845-" + rev + ".dtsi")).read_text()
         for rev in ("v2", "v2.1")}
checks = {
    "v2": ["qcom,pdc-ranges", "irqdomain-map", "qcom,sdm845-pinctrl-v2",
           "qcom,sdr104-wa", "qcom,clk-cpu-osm-v2"],
    "v2.1": ["qcom,enable-ahb-bus-workaround", "qcom,gcc-sdm845-v2.1",
             "qcom,no-asid-retention"],
}
report = {"scope": "Source inventory, not a hardware port or boot validation",
          "boards": {}, "revisions": {}}
for rev, terms in checks.items():
    src = re.sub(r"/\\*.*?\\*/|//[^\\n]*", "", files[rev], flags=re.S)
    found = {term: term in src for term in terms}
    if not all(found.values()):
        raise SystemExit(f"Unexpected downstream {rev} reference: {found}")
    report["revisions"][rev] = {
        "sha256": hashlib.sha256(files[rev].encode()).hexdigest(),
        "reference_tokens": found,
        "includes": re.findall(r'#include\\s+"([^"]+)"', src),
    }
for board in ("p0-v2", "p0-v2.1", "p1-v2.1", "p2-v2.1", "mp-v2.1"):
    report["boards"][board] = {
        "soc_include": "v2" if board == "p0-v2" else "v2.1",
        "revision_hardware_port_verified": False,
    }
out = Path("out/audit")
out.mkdir(parents=True, exist_ok=True)
(out / "five-board-soc-revisions.json").write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps(report, indent=2))
