#!/usr/bin/env python3
"""Check compiled experimental targets; not a hardware validation."""
import json
import subprocess
from pathlib import Path

out = Path("out")
base = out / "arch/arm64/boot/dts/qcom"
boards = {"p0-v2": 60, "p0-v2.1": 60, "p1-v2.1": 61,
          "p2-v2.1": 62, "mp-v2.1": 69}

def prop(path, name):
    return subprocess.check_output(
        ["fdtget", "-t", "x", str(path), "/", name], text=True
    ).split()

report = {"warning": "Experimental only; identical IDs do not establish board compatibility.", "targets": {}}
for board, expected in boards.items():
    for panel in ("ebbg", "tianma"):
        name = f"sdm845-beryllium-experimental-{board}-{panel}.dtb"
        path = base / name
        if not path.is_file():
            raise SystemExit(f"Missing {name}")
        board_id = [int(x, 16) for x in prop(path, "qcom,board-id")]
        if board_id != [expected, 0]:
            raise SystemExit(f"Unexpected board ID in {name}: {board_id}")
        msm_id = prop(path, "qcom,msm-id")
        if not msm_id:
            raise SystemExit(f"Missing MSM ID in {name}")
        report["targets"][name] = {"board_id": board_id, "msm_id_hex": msm_id}
report["p0_selection_warning"] = "P0 v2 and v2.1 share board ID; SoC revision matching is not implemented."
dest = out / "audit/experimental-board-ids.json"
dest.parent.mkdir(parents=True, exist_ok=True)
dest.write_text(json.dumps(report, indent=2) + "\n")
print(dest.read_text())
