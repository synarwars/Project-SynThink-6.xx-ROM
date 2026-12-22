#!/usr/bin/env python3
"""Generate experimental board/panel combinations from upstream panel DTS.
These are NOT vendor board ports; SoC revision and hardware differences remain.
"""
from pathlib import Path
d = Path("arch/arm64/boot/dts/qcom")
boards = [("p0-v2", 60), ("p0-v2.1", 60), ("p1-v2.1", 61),
          ("p2-v2.1", 62), ("mp-v2.1", 69)]
names = []
for panel in ("ebbg", "tianma"):
    source = (d / ("sdm845-xiaomi-beryllium-" + panel + ".dts")).read_text()
    # Keep upstream panel and touch nodes intact, including their supplies.
    marker = '#include "sdm845-xiaomi-beryllium-common.dtsi"'
    if source.count(marker) != 1:
        raise SystemExit("Unexpected upstream panel include")
    for board, board_id in boards:
        name = "sdm845-beryllium-experimental-" + board + "-" + panel
        path = d / (name + ".dts")
        if path.exists():
            raise SystemExit("Refusing to overwrite " + str(path))
        text = source + """
/ {
    model = "Beryllium experimental BOARD PANEL";
    qcom,board-id = <ID 0>;
};
"""
        # Vendor v2 and v2.1 use different SoC match tuples. This only
        # corrects selection metadata; it does NOT port revision hardware.
        soc_revision = 0x20000 if board == "p0-v2" else 0x20001
        text += "\n/ { qcom,msm-id = <321 0x%x>; };\n" % soc_revision
        path.write_text(text.replace("BOARD", board).replace("PANEL", panel).replace("<ID 0>", "<%d 0>" % board_id))
        names.append(name + ".dtb")
Path("out").mkdir(exist_ok=True)
Path("out/experimental-board-targets.txt").write_text("\n".join(names) + "\n")
print("Experimental board/panel targets:", names)
print("SoC revision, vendor hardware and boot selection remain unverified.")
