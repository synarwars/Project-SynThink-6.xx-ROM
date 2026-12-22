#!/usr/bin/env python3
"""Generate experimental board-ID scaffolds, NOT hardware-complete DTBs.
Uses upstream common hardware only; panel and revision differences are unresolved.
"""
from pathlib import Path
d = Path("arch/arm64/boot/dts/qcom")
common = d / "sdm845-xiaomi-beryllium-common.dtsi"
assert common.is_file()
boards = [("p0-v2", 60), ("p0-v2.1", 60), ("p1-v2.1", 61),
          ("p2-v2.1", 62), ("mp-v2.1", 69)]
names = []
for board, board_id in boards:
    name = "sdm845-beryllium-experimental-" + board
    path = d / (name + ".dts")
    assert not path.exists(), path
    path.write_text("""// SPDX-License-Identifier: GPL-2.0
/dts-v1/;
#include "sdm845-xiaomi-beryllium-common.dtsi"

/ {
    model = "Beryllium EXPERIMENTAL BOARD";
    qcom,board-id = <ID 0>;
};
""".replace("EXPERIMENTAL BOARD", "experimental " + board).replace("<ID 0>", "<%d 0>" % board_id))
    names.append(name + ".dtb")
# Explicit target list; do not include in production packaging.
Path("out").mkdir(exist_ok=True)
Path("out/experimental-board-targets.txt").write_text("\\n".join(names).replace("\\n", "\n") + "\n")
print("Generated experimental source scaffolds:", names)
print("No panel selection, SoC revision or vendor compatibility validation.")
