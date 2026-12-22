#!/usr/bin/env python3
"""Report compiled panel supplies without guessing vendor rail equivalence."""
from pathlib import Path
import subprocess

def get(dtb, node, prop, kind="x"):
    result = subprocess.run(["fdtget", "-t", kind, str(dtb), node, prop],
                            text=True, capture_output=True)
    if result.returncode:
        raise subprocess.CalledProcessError(result.returncode, result.args,
                                            output=result.stdout, stderr=result.stderr)
    return result.stdout.strip()

def nodes(dtb, node="/"):
    yield node
    children = subprocess.check_output(["fdtget", "-l", str(dtb), node], text=True)
    for child in children.splitlines():
        yield from nodes(dtb, node.rstrip("/") + "/" + child)

files = sorted(Path("out/arch/arm64/boot/dts/qcom").glob("sdm845-beryllium-*-*.dtb"))
files = [p for p in files if p.stem.endswith(("-ebbg", "-tianma"))]
if len(files) != 10:
    raise SystemExit(f"Expected 10 native board/panel DTBs, found {len(files)}")
out = Path("out/audit/panel-supplies")
out.mkdir(parents=True, exist_ok=True)
for dtb in files:
    paths = list(nodes(dtb))
    handles = {}
    for node in paths:
        try:
            handle = int(get(dtb, node, "phandle"), 16)
        except subprocess.CalledProcessError:
            continue
        if handle in handles:
            raise SystemExit(f"Duplicate phandle in {dtb}: {handle:x}")
        handles[handle] = node
    panels = []
    for node in paths:
        try:
            compatible = get(dtb, node, "compatible", "s")
        except subprocess.CalledProcessError:
            continue
        matches = set(compatible.split()) & {"ebbg,ft8719", "novatek,nt36672a"}
        if matches:
            # A disabled panel or ancestor cannot be selected as an active
            # device merely because its compatible string exists in the DTB.
            current = node
            while True:
                try:
                    status = get(dtb, current, "status", "s")
                except subprocess.CalledProcessError:
                    status = "okay"
                if status not in ("okay", "ok"):
                    raise SystemExit(f"Inactive panel path in {dtb}: {current} ({status})")
                if current == "/":
                    break
                current = current.rsplit("/", 1)[0] or "/"
            panels.append((node, ",".join(sorted(matches))))
    if len(panels) != 1:
        raise SystemExit(f"Expected one supported panel in {dtb}: {panels}")
    panel, compatible = panels[0]
    report = [f"{dtb.name}: {compatible} at {panel}"]
    for prop in ("vddio-supply", "vddpos-supply", "vddneg-supply"):
        value = get(dtb, panel, prop).split()
        if len(value) != 1 or int(value[0], 16) not in handles:
            raise SystemExit(f"Unresolved {prop} in {dtb}")
        target = handles[int(value[0], 16)]
        report.append(f"{prop} -> {target}")
        for field in ("regulator-min-microvolt", "regulator-max-microvolt",
                      "regulator-min-microamp", "regulator-max-microamp"):
            try:
                report.append(f"  {field}: {get(dtb, target, field)} (hex cells)")
            except subprocess.CalledProcessError:
                report.append(f"  {field}: not specified on provider")
        properties = subprocess.check_output(["fdtget", "-p", str(dtb), target], text=True).splitlines()
        for field in ("regulator-boot-on", "regulator-always-on"):
            report.append(f"  {field}: {field in properties}")
    for name in ("disp_vci_vreg", "disp_vddio_vreg"):
        matches = []
        for node in paths:
            try:
                if get(dtb, node, "regulator-name", "s") == name:
                    matches.append(node)
            except subprocess.CalledProcessError:
                pass
        if len(matches) != 1:
            raise SystemExit(f"Expected one {name} in {dtb}: {matches}")
        report.append(f"{name}: {matches[0]} (not mapped to upstream panel supplies)")
    report.append("Vendor rail sequencing and electrical equivalence remain unverified.")
    (out / (dtb.stem + ".txt")).write_text("\n".join(report) + "\n")
    print("\n".join(report))
