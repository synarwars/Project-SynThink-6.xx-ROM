# Xiaomi Beryllium device-tree port status (Linux 6.18)

This document tracks the five Beryllium board revisions targeted by this tree.
It is a porting checklist, not a claim that the DTBs are boot-ready.

## Board identity mapping

The board IDs and MSM IDs below were cross-checked against the Beryllium
downstream device-tree sources in
`Kaiyaa77Ar/kernel_419_xiaomi_beryllium` at commit
`1caca3f39a192faeb5c4db761e21cfc6dabeaf2a`.

| Local DTB | Downstream board name | `qcom,board-id` | `qcom,msm-id` |
|---|---|---:|---:|
| `sdm845-beryllium-p0-v2.dtb` | Beryllium P0 v2 | `<60 0>` | `<321 0x20000>` |
| `sdm845-beryllium-p0-v2.1.dtb` | Beryllium P0 v2.1 | `<60 0>` | `<321 0x20001>` |
| `sdm845-beryllium-p1-v2.1.dtb` | Beryllium P1 v2.1 | `<61 0>` | `<321 0x20001>` |
| `sdm845-beryllium-p2-v2.1.dtb` | Beryllium P2 v2.1 | `<62 0>` | `<321 0x20001>` |
| `sdm845-beryllium-mp-v2.1.dtb` | Beryllium MP v2.1 | `<69 0>` | `<321 0x20001>` |

The local DTS files currently carry these board/MSM identifiers. The values
are therefore source-verified; they are not inferred from the local naming.

## Current implementation state

- All five board DTS files are present and listed in the Qualcomm DTS Makefile.
- All five currently include the same
  `sdm845-xiaomi-beryllium-common.dtsi`. They do not yet include the
  revision-specific downstream P0/P1/P2/MP pinctrl and board overlays.
- The EBBG and Tianma display descriptions are separate DTS files. They are
  not yet composed into five independently selectable board+panel DTBs.
- Tianma touch uses `novatek,nt36672a-ts`, for which this tree has the
  `novatek-nvt-ts` driver.
- EBBG touch is declared as `focaltech,ft8719`. Linux 6.18 already has
  FT8719 support in the in-tree `edt-ft5x06` driver (`edt-ft5x06.c`): its OF
  match table contains `focaltech,ft8719`, and the chip data advertises up to
  10 touch points. The `edt-ft5x06.yaml` binding also accepts this compatible.
  A separate Xiaomi-specific touchscreen-driver port is therefore not a
  prerequisite for basic FT8719 matching. The generic `defconfig` currently
  selects `CONFIG_TOUCHSCREEN_EDT_FT5X06=m`, so the build/package path must
  ensure `edt-ft5x06.ko` is installed and loaded, or a Beryllium build config
  must make it built-in. This does not by itself validate EBBG power/reset
  sequencing or prove touchscreen operation on hardware.

## Required work before calling the five DTBs complete

1. Port the board-specific P0/P1/P2/MP pinctrl and overlay differences onto
   the Linux 6.18 Qualcomm DTSI layout. Preserve the verified board/MSM IDs.
2. Reconcile the common memory, regulator, GPIO, storage, camera, audio and
   display nodes against the downstream board sources and Linux 6.18 bindings.
3. Define the intended DTB selection scheme for the two display panels and
   five board revisions, then make the build targets match that scheme.
4. Ensure `CONFIG_TOUCHSCREEN_EDT_FT5X06` is available to the EBBG boot
   environment (built-in, or packaged and loaded as a module). Validate the
   EBBG touchscreen regulator, GPIO, IRQ and pinctrl sequencing against
   hardware before claiming touch support.
5. Build all intended DTBs and run `dtbs_check`; fix errors before any
   boot-readiness claim. Hardware boot testing is still required.

## Reference

- Downstream device tree: `Kaiyaa77Ar/kernel_419_xiaomi_beryllium`,
  commit `1caca3f39a192faeb5c4db761e21cfc6dabeaf2a`.
- The downstream board DTS files are under
  `arch/arm64/boot/dts/xiaomi/beryllium/`.
