.. SPDX-License-Identifier: GPL-2.0

==================================================
Xiaomi Beryllium SDM845 - Linux 6.18 porting status
==================================================

Scope
=====

This note tracks five Beryllium board revisions and their EBBG/Tianma
panel variants. It is an engineering status report, not a claim that the
DTBs are ready to flash or have been tested on hardware.

Board DTB inventory
===================

=============================== =============== ==========================
DTB                             Board ID        MSM ID
=============================== =============== ==========================
sdm845-beryllium-p0-v2.dtb      <60 0>          <321 0x20000>
sdm845-beryllium-p0-v2.1.dtb    <60 0>          <321 0x20001>
sdm845-beryllium-p1-v2.1.dtb    <61 0>          <321 0x20001>
sdm845-beryllium-p2-v2.1.dtb    <62 0>          <321 0x20001>
sdm845-beryllium-mp-v2.1.dtb    <69 0>          <321 0x20001>
=============================== =============== ==========================

The board/MSM identifiers match the corresponding downstream Beryllium
board DTS definitions. This source-level cross-check does not replace
validation of the bootloader's board identification on each physical device.

Current implementation
======================

* Each board DTS sets its model, compatible, board ID, and MSM ID, then
  includes the appropriate P0/P1/P2/MP structural device layer. The P0 layer
  includes sdm845-xiaomi-beryllium-common.dtsi.
* The common DTSI supplies the SDM845 base description, PMIC descriptions,
  reserved-memory layout, and the currently ported shared device nodes.
* EBBG and Tianma are represented by separate overlay sources:
  sdm845-xiaomi-beryllium-ebbg.dtso and
  sdm845-xiaomi-beryllium-tianma.dtso.
* The Qualcomm DTS Makefile defines ten composite DTB targets, pairing each
  of the five board base DTBs with exactly one panel overlay.
* The five base board DTS files are still marked experimental. They now
  select the P0/P1/P2/MP structural device inheritance layers described below.
  These layers preserve the downstream revision ordering, but do not yet
  contain the full board-specific pinctrl and hardware differences.

Downstream board revision inheritance
======================================

The downstream 4.19 source at commit
1caca3f39a192faeb5c4db761e21cfc6dabeaf2a uses a shared Beryllium device
include with a revision inheritance chain:

* P0 v2 includes the P0 shared device DTSI and P0 pinctrl DTSI, with the
  SDM845 v2 SoC description.
* P0 v2.1 uses the same P0 shared device and pinctrl DTSIs, but switches to
  the SDM845 v2.1 SoC description.
* P1 v2.1 uses the P1 pinctrl and P1 device layer; P1 device includes P0.
* P2 v2.1 uses the P2 pinctrl and P2 device layer; P2 device includes P1.
* MP v2.1 uses the MP pinctrl and MP device layer; MP device includes P2.
  These are inheritance layers, not independent full hardware descriptions.
* The downstream SDM845 v2.1 layer itself includes v2 and changes the SPMI
  AHB-workaround property, GCC compatible, and Apps SMMU ASID-retention
  property. The 6.18 port must map these differences to current bindings and
  drivers rather than assuming the five board IDs alone distinguish them.

This confirms that the five 6.18 targets should not be treated as five
unrelated board designs. The 6.18 tree now mirrors the downstream device
inheritance chain using sdm845-xiaomi-beryllium-p0.dtsi,
sdm845-xiaomi-beryllium-p1.dtsi, sdm845-xiaomi-beryllium-p2.dtsi and
sdm845-xiaomi-beryllium-mp.dtsi. Both P0 revisions use the P0 device layer;
P1, P2 and MP select their corresponding inherited layer.

This is a structural port only: it deliberately does not copy legacy
downstream-only nodes or properties. The revision-specific SoC changes and
the board-specific pinctrl/hardware nodes still need a deliberate mapping
to current upstream SDM845 labels, bindings and drivers. The downstream
pinctrl inheritance is also P0 -> P1 -> P2 -> MP; the 6.18 touchscreen
GPIO31/32 states already exist in the common DTSI, so they are not duplicated
in separate per-board pinctrl files.

P0 hardware audit (downstream comparison)
==========================================

The downstream P0 device layer contains additional Beryllium-specific
hardware descriptions that are not represented by the current 6.18 P0
inheritance layer yet. The audit identified, among others:

* Display fixed regulators disp_vci_vreg (3.0 V, TLMM GPIO35) and
  disp_vddio_vreg (1.8 V, TLMM GPIO90), plus the fingerprint supply on GPIO94.
  These three P0 fixed regulators are now defined in the P0 device layer;
  the common DSI panel node consumes disp_vddio_vreg, while its positive and
  negative rails remain the PMIC LAB/IBB supplies.
* Fingerprint nodes and their GPIO37 reset / GPIO121 interrupt wiring.
* SD card detect on TLMM GPIO126.
* Display-panel-specific supply/reset and backlight configuration, including
  panel reset on TLMM GPIO6.
* Additional camera, LED-flash, charger, fuel-gauge, haptics, audio-amplifier,
  USB PHY and thermal-zone configuration.

These are recorded as porting targets, not copied verbatim: the downstream
4.19 source uses vendor-only compatibles, properties, labels and sometimes
obsolete binding conventions. Before adding any node, map its provider,
GPIO polarity, supply consumer and 6.18 binding; preserve the existing
common panel/touch definitions and avoid duplicate GPIO31/32 pinctrl states.
The downstream P1/P2/MP device and pinctrl files are inheritance-only
includes of the preceding revision, so the primary board-specific hardware
port begins with the P0 layer.


Touchscreen support
===================

The Tianma overlay declares novatek,nt36672a-ts, matched by the in-tree
Novatek NVT touchscreen driver.

The EBBG overlay declares focaltech,ft8719. Linux 6.18 already matches this
compatible in drivers/input/touchscreen/edt-ft5x06.c, and the
edt-ft5x06.yaml binding lists it. A separate Xiaomi FT8719 driver port is
not required for basic compatible matching. The current generic defconfig
sets CONFIG_TOUCHSCREEN_EDT_FT5X06=m, so a device build must either package
and load edt-ft5x06.ko or enable the driver built-in. This does not validate
the EBBG regulator, reset, IRQ, or pinctrl sequence on hardware.

Required work before marking the five DTBs complete
===================================================

#. Reconcile the common memory, regulator, GPIO, storage, camera, audio,
   display and pinctrl nodes against the downstream board sources and
   Linux 6.18 bindings.
#. Port any genuine P0/P1/P2/MP hardware differences without blindly copying
   legacy 4.19 nodes whose providers or bindings changed in 6.18.
#. Build and inspect all five base DTBs, both panel DTBOs, and all ten
   composite board/panel DTBs. Confirm that packaging selects the matching
   composite for the physical panel.
#. Ensure CONFIG_TOUCHSCREEN_EDT_FT5X06 is built-in or its module is packaged
   and loaded for EBBG devices.
#. Run dtbs_check and resolve binding/schema errors.
#. Verify bootloader board selection and test each supported board/panel
   combination on hardware before removing the experimental warning.

Validation status
=================

The five base board DTBs, two panel DTBOs, and all ten composite
board/panel DTBs passed the GitHub Actions build job at commit
1f6205b8bdefe1c1b9fa764a1a511fb1678a6fd7 (run 50979214422). This latest
run also passed the preflight check for all five board-to-revision include
links and the P0 -> P1 -> P2 -> MP inheritance chain. It uploaded the artifact
beryllium-linux-6.18-five-boards-ten-panel-combinations (artifact ID
17513489406). The earlier identifier cleanup remains part of the tested
history: MP board/MSM identifiers are defined only in the MP board DTS,
not in the common DTSI.

The workflow builds the small Beryllium target set serially (-j1) to avoid
concurrent writes to a shared overlay dependency. This successful job proves
that the listed DTB/DTBO targets compile and are non-empty; it does not prove
that their hardware descriptions are complete or correct.

No dtbs_check result, overlay-application test, or handset boot test is
recorded. The five board DTBs must remain experimental until those checks
and the missing revision-specific hardware port are completed.
