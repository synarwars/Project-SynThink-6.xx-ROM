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
- EBBG touch is declared as `focaltech,ft8719`. No matching FT8719
  touchscreen driver is currently integrated in this Linux 6.18 tree.
  The downstream reference contains a Xiaomi Focaltech driver and FT8719
  firmware/pramboot assets; this implementation needs a deliberate 6.18
  API port, not just a compatible-string alias.

## Required work before calling the five DTBs complete

1. Port the board-specific P0/P1/P2/MP pinctrl and overlay differences onto
   the Linux 6.18 Qualcomm DTSI layout. Preserve the verified board/MSM IDs.
2. Reconcile the common memory, regulator, GPIO, storage, camera, audio and
   display nodes against the downstream board sources and Linux 6.18 bindings.
3. Define the intended DTB selection scheme for the two display panels and
   five board revisions, then make the build targets match that scheme.
4. Port and enable the FT8719 touchscreen driver for EBBG, or explicitly
   exclude EBBG from a supported-boot claim until it exists.
5. Build all intended DTBs and run `dtbs_check`; fix errors before any
   boot-readiness claim. Hardware boot testing is still required.

## Reference

- Downstream device tree: `Kaiyaa77Ar/kernel_419_xiaomi_beryllium`,
  commit `1caca3f39a192faeb5c4db761e21cfc6dabeaf2a`.
- The downstream board DTS files are under
  `arch/arm64/boot/dts/xiaomi/beryllium/`.
