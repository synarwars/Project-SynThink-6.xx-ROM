.. SPDX-License-Identifier: GPL-2.0

==================================================
Xiaomi Beryllium SDM845 - Linux 6.18 porting status
==================================================

Scope
=====

This note tracks the five board DTBs currently listed in
arch/arm64/boot/dts/qcom/Makefile. It is an engineering audit, not a
claim that the DTBs are ready to flash or have been tested on hardware.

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

The values above are the values currently encoded in the five DTS files.
They have not yet been independently verified against bootloader board
identification data for every physical revision. Do not treat the table as
proof that a particular DTB matches a handset.

Current implementation
======================

* Each board DTS currently includes sdm845-xiaomi-beryllium-common.dtsi and
  sets its model, compatible, board ID, and MSM ID.
* The common DTSI supplies the SDM845 base description, PMIC descriptions,
  reserved-memory layout, and shared device nodes.
* EBBG and Tianma panel selection is now represented by separate overlay
  sources: sdm845-xiaomi-beryllium-ebbg.dtso and
  sdm845-xiaomi-beryllium-tianma.dtso. The Makefile builds both as DTBOs.
* Apply exactly one matching panel overlay to the selected board base DTB.
  The overlays are not automatically merged into the five board DTBs, and
  no board/panel-combination image is produced by this change.
* The five board DTS files are still marked experimental in the Makefile.

Touchscreen dependency
======================

The Tianma DTS declares novatek,nt36672a-ts. The Linux 6.18 tree has the
Novatek NVT touchscreen driver and a matching Device Tree schema.

The EBBG DTS declares focaltech,ft8719. No matching FT8719 driver or binding
has been integrated into this Linux 6.18 tree yet. The supplied downstream
4.19 reference contains Xiaomi FocalTech driver sources, including FT8719
firmware support, but those sources require a deliberate API and build-system
port before they can be used here. A compatible string in DTS alone does not
provide touchscreen support.

Required work before marking the five DTBs complete
===================================================

#. Verify each board ID and MSM ID against the actual downstream board
   definitions / bootloader matching data; retain no guessed mapping.
#. Port the board-specific hardware description into the shared DTSI and
   per-board DTS files, including the required SDM845 v2/v2.1 differences.
#. Define a deterministic way to select EBBG versus Tianma for each board
   (five board DTBs with a selected panel, or ten explicit board/panel
   combinations). Do not assume the two standalone panel DTBs are
   automatically merged with the five board DTBs.
#. Port and integrate the FT8719 touchscreen driver and its Device Tree
   binding before declaring EBBG touch supported.
#. Build all intended DTBs and run dtbs_check; resolve compile and schema
   errors before any hardware test.
#. Confirm bootloader selection and test each applicable board/panel
   combination on hardware before removing the experimental warning.

Validation status
=================

Panel overlay source files and Makefile entries have been committed, but no
successful DTB/DTBO build, overlay-application test, dtbs_check result, or
handset boot test is recorded. The five board DTBs must remain classified as
experimental until those checks are completed. The EBBG overlay still cannot
provide working touch input until the FT8719 driver is ported and enabled.
