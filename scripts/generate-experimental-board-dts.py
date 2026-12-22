#!/usr/bin/env python3
"""Generate experimental board/panel combinations from upstream panel DTS.
These are NOT vendor board ports; SoC revision and hardware differences remain.
"""
from pathlib import Path
import re

# Read the pinned downstream roots fetched by the workflow. Fail closed if
# their board IDs or SoC includes change; these are not hardware ports.
reference = Path('vendor-reference/arch/arm64/boot/dts/xiaomi/beryllium')
roots = {'p0-v2': 'beryllium-p0-v2.dts', 'p0-v2.1': 'beryllium-p0-v2.1.dts',
         'p1-v2.1': 'beryllium-p1-v2.1.dts', 'p2-v2.1': 'beryllium-p2-v2.1.dts',
         'mp-v2.1': 'beryllium-mp-v2.1.dts'}

def reference_id(board, expected):
    source = (reference / roots[board]).read_text()
    source = re.sub(r'/\*.*?\*/|//[^\n]*', '', source, flags=re.S)
    ids = re.findall(r'qcom,board-id\s*=\s*<\s*(\d+)\s+(\d+)\s*>\s*;', source)
    soc = re.findall(r'#include\s+"\.\./\.\./qcom/(sdm845-v2(?:\.1)?\.dtsi)"', source)
    expected_soc = 'sdm845-v2.dtsi' if board == 'p0-v2' else 'sdm845-v2.1.dtsi'
    if ids != [(str(expected), '0')] or soc != [expected_soc]:
        raise SystemExit(f'Unexpected vendor root for {board}: {ids}, {soc}')
    model = re.findall(r'model\s*=\s*"([^"]+)"\s*;', source)
    compatible = re.findall(r'compatible\s*=\s*"qcom,sdm845-mtp"\s*,\s*"qcom,sdm845"\s*,\s*"qcom,mtp"\s*;', source)
    if len(model) != 1 or len(compatible) != 1:
        raise SystemExit(f"Unexpected vendor model or compatible for {board}")
    # Check the board-specific vendor include chain; not yet an upstream port.
    chains = {"p0-v2": ["p0"], "p0-v2.1": ["p0"],
              "p1-v2.1": ["p1", "p0"], "p2-v2.1": ["p2", "p1", "p0"],
              "mp-v2.1": ["mp", "p2", "p1", "p0"]}
    chain = chains[board]
    for index, stage in enumerate(chain):
        path = reference / ("beryllium-" + stage + ".dtsi")
        body = re.sub(r'/\*.*?\*/|//[^\n]*', '', path.read_text(), flags=re.S)
        if index + 1 < len(chain):
            target = "beryllium-" + chain[index + 1] + ".dtsi"
            if not re.search(r'#include\s+"' + re.escape(target) + r'"', body):
                raise SystemExit(f"Unexpected vendor include chain: {path}")
        elif not all(t in body for t in ("beryllium-p0-camera-sensor-mtp.dtsi", "xiaomi_common.dtsi")):
            raise SystemExit(f"Missing vendor base includes: {path}")
    return int(ids[0][0]), model[0]

def touchscreen_pinctrl():
    # Translate only the four vendor touchscreen states into upstream's flat
    # pinctrl binding. All five vendor roots inherit the same p0 pinctrl.
    source = (reference / "beryllium-p0-pinctrl.dtsi").read_text()
    source = re.sub(r'/\*.*?\*/|//[^\n]*', '', source, flags=re.S)
    states = [
        ("ts_int_active_br", "ts_int_default", "gpio31", 16, "bias-pull-down", "input-enable"),
        ("ts_reset_active_br", "ts_reset_default", "gpio32", 16, None, "output-high"),
        ("ts_int_suspend", "ts_int_sleep", "gpio31", 2, "bias-pull-down", "input-enable"),
        ("ts_reset_suspend", "ts_reset_sleep", "gpio32", 2, "bias-disable", "output-low"),
    ]
    result = "\n&tlmm {\n"
    for vendor, upstream, pin, drive, bias, direction in states:
        match = re.search(r'\b' + vendor + r':\s*[\w-]+\s*\{\s*mux\s*\{([^{}]*)\};\s*config\s*\{([^{}]*)\};\s*\};', source)
        if not match:
            raise SystemExit("Missing vendor touchscreen state: " + vendor)
        mux, config = match.groups()
        if not all(re.search(pattern, part) for pattern, part in [
            (r'pins\s*=\s*"' + pin + r'"', mux),
            (r'function\s*=\s*"gpio"', mux),
            (r'pins\s*=\s*"' + pin + r'"', config),
            (r'drive-strength\s*=\s*<\s*' + str(drive) + r'\s*>', config),
            (r'\b' + direction + r'\s*;', config),
        ]) or (bias and not re.search(r'\b' + bias + r'\s*;', config)):
            raise SystemExit("Unexpected vendor touchscreen configuration: " + vendor)
        result += f'    synthink_{upstream}: synthink-{upstream.replace("_", "-")}-state {{\n'
        result += f'        pins = "{pin}"; function = "gpio"; drive-strength = <{drive}>;\n'
        if bias:
            result += f'        {bias};\n'
        result += f'        {direction};\n    }};\n'
    return result + "};\n"

touch_states = touchscreen_pinctrl()

def display_pinctrl():
    # Translate the shared vendor SDE DSI pin group to upstream pinctrl.
    source = (reference / "beryllium-p0-pinctrl.dtsi").read_text()
    source = re.sub(r'/\*.*?\*/|//[^\n]*', '', source, flags=re.S)
    result = "\n&tlmm {\n"
    for name, drive, bias in (("active", 8, "bias-disable"),
                              ("suspend", 2, "bias-pull-down")):
        label = "sde_dsi_" + name
        match = re.search(r'\b' + label + r':\s*[\w-]+\s*\{\s*mux\s*\{([^{}]*)\};\s*config\s*\{([^{}]*)\};\s*\};', source)
        if not match:
            raise SystemExit("Missing vendor display state: " + label)
        mux, config = match.groups()
        pins = r'pins\s*=\s*"gpio6"\s*,\s*"gpio10"\s*;'
        if not (re.search(pins, mux) and re.search(pins, config)
                and re.search(r'function\s*=\s*"gpio"\s*;', mux)
                and re.search(r'drive-strength\s*=\s*<\s*' + str(drive) + r'\s*>', config)
                and re.search(r'\b' + bias + r'(?:\s*=\s*<\s*0\s*>)?\s*;', config)):
            raise SystemExit("Unexpected vendor display state: " + label)
        result += f'    synthink_dsi_{name}: synthink-dsi-{name}-state {{\n'
        result += f'        pins = "gpio6", "gpio10"; function = "gpio";\n'
        result += f'        drive-strength = <{drive}>; {bias};\n    }};\n'
    return result + "};\n&mdss_dsi0 {\n    pinctrl-names = \"default\", \"sleep\";\n    pinctrl-0 = <&synthink_dsi_active>;\n    pinctrl-1 = <&synthink_dsi_suspend>;\n};\n"

display_states = display_pinctrl()

def fingerprint_pinctrl():
    # Vendor P0 FPC reset states, inherited by all five roots. Keep the
    # vendor driver node separate: upstream driver availability is unverified.
    source = (reference / "beryllium-p0-pinctrl.dtsi").read_text()
    source = re.sub(r'/\*.*?\*/|//[^\n]*', '', source, flags=re.S)
    result = "\n&tlmm {\n"
    for label, suffix, level in (("msm_gpio_37", "reset", "output-low"),
                                  ("msm_gpio_37_output_high", "active", "output-high")):
        match = re.search(r'\b' + label + r':\s*[\w-]+\s*\{\s*mux\s*\{([^{}]*)\};\s*config\s*\{([^{}]*)\};\s*\};', source)
        if not match:
            raise SystemExit("Missing vendor FPC state: " + label)
        mux, config = match.groups()
        if not (all(re.search(r'pins\s*=\s*"gpio37"\s*;', part) for part in (mux, config))
                and re.search(r'function\s*=\s*"gpio"\s*;', mux)
                and re.search(r'drive-strength\s*=\s*<\s*2\s*>', config)
                and re.search(r'bias-disable\s*;', config)
                and re.search(r'\b' + level + r'\s*;', config)):
            raise SystemExit("Unexpected vendor FPC state: " + label)
        result += f'    synthink_fpc_{suffix}: synthink-fpc-{suffix}-state {{\n'
        result += f'        pins = "gpio37"; function = "gpio"; drive-strength = <2>; bias-disable; {level};\n    }};\n'
    return result + "};\n"

fingerprint_states = fingerprint_pinctrl()

def fingerprint_supply():
    # Shared vendor P0 supply; no fingerprint driver is implied.
    source = (reference / "beryllium-p0.dtsi").read_text()
    source = re.sub(r'/\*.*?\*/|//[^\n]*', '', source, flags=re.S)
    match = re.search(r'fp_vdd_vreg:\s*fp_vdd_vreg\s*\{([^{}]*)\};', source)
    if not match:
        raise SystemExit("Missing vendor fingerprint supply")
    body = match.group(1)
    checks = [r'compatible\s*=\s*"regulator-fixed"\s*;',
              r'regulator-name\s*=\s*"fp_vdd_vreg"\s*;',
              r'startup-delay-us\s*=\s*<\s*4000\s*>\s*;',
              r'enable-active-high\s*;',
              r'gpio\s*=\s*<&tlmm\s+94\s+0>\s*;',
              r'regulator-always-on\s*;']
    if not all(re.search(pattern, body) for pattern in checks):
        raise SystemExit("Unexpected vendor fingerprint supply")
    return """
/ {
    synthink_fp_vdd: regulator-fp-vdd {
        compatible = "regulator-fixed";
        regulator-name = "fp_vdd_vreg";
        startup-delay-us = <4000>;
        enable-active-high;
        gpio = <&tlmm 94 GPIO_ACTIVE_HIGH>;
        regulator-always-on;
    };
};
"""

fingerprint_supply_state = fingerprint_supply()


def display_supplies():
    # Vendor P0 display rails are shared by the five board roots.
    source = (reference / "beryllium-p0.dtsi").read_text()
    source = re.sub(r'/\*.*?\*/|//[^\n]*', '', source, flags=re.S)
    result = "\n/ {\n"
    for name, pin, delay in (("disp_vci_vreg", 35, "start-delay-us"),
                             ("disp_vddio_vreg", 90, "startup-delay-us")):
        match = re.search(r'\b' + name + r':\s*' + name + r'\s*\{([^{}]*)\};', source)
        if not match:
            raise SystemExit("Missing vendor display supply: " + name)
        body = match.group(1)
        checks = [r'compatible\s*=\s*"regulator-fixed"\s*;',
                  r'regulator-name\s*=\s*"' + name + r'"\s*;',
                  r'\b' + delay + r'\s*=\s*<\s*4000\s*>\s*;',
                  r'enable-active-high\s*;', r'regulator-boot-on\s*;',
                  r'gpio\s*=\s*<&tlmm\s+' + str(pin) + r'\s+0\s*>\s*;']
        if not all(re.search(pattern, body) for pattern in checks):
            raise SystemExit("Unexpected vendor display supply: " + name)
        # Upstream fixed-regulator uses startup-delay-us, including VCI.
        result += f'''
    synthink_{name}: regulator-{name.replace("_", "-")} {{
        compatible = "regulator-fixed";
        regulator-name = "{name}";
        startup-delay-us = <4000>;
        enable-active-high;
        regulator-boot-on;
        gpio = <&tlmm {pin} GPIO_ACTIVE_HIGH>;
    }};
'''
    return result + "};\n"

display_supply_states = display_supplies()

d = Path("arch/arm64/boot/dts/qcom")
boards = [("p0-v2", 60), ("p0-v2.1", 60), ("p1-v2.1", 61),
          ("p2-v2.1", 62), ("mp-v2.1", 69)]
names = []
boards = [(board, *reference_id(board, expected)) for board, expected in boards]
for panel in ("ebbg", "tianma"):
    source = (d / ("sdm845-xiaomi-beryllium-" + panel + ".dts")).read_text()
    # Keep upstream panel and touch nodes intact, including their supplies.
    marker = '#include "sdm845-xiaomi-beryllium-common.dtsi"'
    if source.count(marker) != 1:
        raise SystemExit("Unexpected upstream panel include")
    for board, board_id, vendor_model in boards:
        name = "sdm845-beryllium-experimental-" + board + "-" + panel
        path = d / (name + ".dts")
        if path.exists():
            raise SystemExit("Refusing to overwrite " + str(path))
        text = source + """
/ {
    model = "VENDOR_MODEL (experimental PANEL)";
    qcom,board-id = <ID 0>;
};
"""
        # Vendor v2 and v2.1 use different SoC match tuples. This only
        # corrects selection metadata; it does NOT port revision hardware.
        soc_revision = 0x20000 if board == "p0-v2" else 0x20001
        text += "\n/ { qcom,msm-id = <321 0x%x>; };\n" % soc_revision
        # Use the translated vendor touch states on every board/panel tree.
        for state in ("ts_int_default", "ts_reset_default", "ts_int_sleep", "ts_reset_sleep"):
            token = "&" + state
            if text.count(token) != 1:
                raise SystemExit("Unexpected upstream touchscreen reference: " + token)
            text = text.replace(token, "&synthink_" + state)
        text += touch_states + display_states + fingerprint_states + fingerprint_supply_state + display_supply_states
        path.write_text(text.replace("VENDOR_MODEL", vendor_model).replace("PANEL", panel).replace("<ID 0>", "<%d 0>" % board_id))
        names.append(name + ".dtb")
Path("out").mkdir(exist_ok=True)
Path("out/experimental-board-targets.txt").write_text("\n".join(names) + "\n")
print("Experimental board/panel targets:", names)
print("SoC revision, vendor hardware and boot selection remain unverified.")
