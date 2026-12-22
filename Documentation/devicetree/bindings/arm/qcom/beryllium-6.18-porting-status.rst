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

The board IDs and MSM IDs match the corresponding downstream Chimera board
DTS definitions (P0 v2, P0 v2.1, P1 v2.1, P2 v2.1, and MP v2.1). This
cross-check confirms the source mapping, but does not replace validation of
the bootloader's board-identification data on each physical revision.

Current implementation
======================

* Each board DTS currently includes sdm845-xiaomi-beryllium-common.dtsi and
  sets its model, compatible, board ID, and MSM ID.
* The common DTSI supplies the SDM845 base description, PMIC descriptions,
  reserved-memory layout, and shared device nodes.
* EBBG and Tianma panel selection is now represented by separate overlay
  sources: sdm845-xiaomi-beryllium-ebbg.dtso and
  sdm845-xiaomi-beryllium-tianma.dtso. The Makefile builds both as DTBOs.
* The Makefile now defines ten composite DTBs: each of the five board base
  DTBs combined with exactly one EBBG or Tianma overlay. These are the
  board/panel outputs intended for subsequent validation and packaging.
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

#. Verify that the bootloader on each supported handset selects the expected
   board ID / MSM ID pair; the source-level mappings are cross-checked.
#. Port the board-specific hardware description into the shared DTSI and
   per-board DTS files, including the required SDM845 v2/v2.1 differences.
#. Build and inspect all ten composite board/panel DTBs; confirm that the
   boot image packaging selects the correct composite for the physical panel.
#. Port and integrate the FT8719 touchscreen driver and its Device Tree
   binding before declaring EBBG touch supported.
#. Build all intended DTBs and run dtbs_check; resolve compile and schema
   errors before any hardware test.
#. Confirm bootloader selection and test each applicable board/panel
   combination on hardware before removing the experimental warning.

Validation status
=================

Panel overlay sources, ten composite DTB targets, and a CI build matrix have
been committed. The latest CI run must still complete successfully before
claiming a validated build. No successful overlay-application test,
dtbs_check result, or handset boot test is recorded. The five board DTBs must
remain classified as experimental until those checks are completed. The EBBG
overlay still cannot provide working touch input until the FT8719 driver is
ported and enabled.
