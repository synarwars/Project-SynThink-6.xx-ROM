# Main-to-kernel-6.18 integration

Date: 2026-12-22

## Ported project files

The project-only files from `main` were brought into `kernel-6.18` without replacing the Linux 6.18 source tree:

- `README.md`, `THIRD_PARTY_NOTICES.md`
- `docs/PROJECT-LOG.md`, `docs/BERYLLIUM-FIVE-DTB.md`, this integration record
- `manifests/synthink.xml`
- Source/vendor, board-selection, SoC-revision, panel-supply, memory-map, XBL, ramoops and compiled-DTB audit scripts under `scripts/`
- AOSP source sync helper `scripts/sync-aosp.sh`
- Validation, memory-audit, manual build entry-point and retired-import workflows under `.github/workflows/`

## Workflow consolidation

The older `main` build workflow was not copied verbatim because it checked out a historical kernel commit and generated experimental board DTBs that do not match the native five-board/ten-panel targets in `kernel-6.18`.

Its applicable work was integrated into `.github/workflows/beryllium-dtbs.yml`:

- Android 13 Binder, filesystem, SELinux, seccomp, pstore and Qualcomm platform config requests with post-Kconfig assertions
- Explicit MAX77705 REGMAP_IRQ dependency
- Pinned downstream Beryllium reference source retrieval
- Vendor board include, SoC revision and panel-power inventory
- Five-board/two-panel selection and DTB comparison checks
- Compiled panel-supply, XBL reservation, memory-range and ramoops-candidate checks
- Kernel module installation, module list and module archive in the build artifact
- Build entry point exposed through `.github/workflows/build-beryllium.yml`

The old import workflow is retained only as a retired guard. It deliberately cannot overwrite the already-existing `kernel-6.18` branch.

## Important limits

- The audit scripts are static/source checks; they do not prove bootloader selection or physical-device boot.
- The AOSP manifest and sync helper are inherited project integration inputs, not proof that an Android 13 ROM has been built.
- The historical ramoops address is only checked for static reservation collisions; this does not establish DRAM or secure-world ownership.
- No boot image or flashable package is claimed by this integration.
- CI must pass on the resulting branch before the restored build configuration is considered validated.


## Source changes made persistent

The following changes from the former build-time patching steps are now committed in the kernel source rather than being applied transiently by CI:

- `drivers/mfd/Kconfig`: MAX77705 selects `REGMAP_IRQ`.
- `sdm845-xiaomi-beryllium-common.dtsi`: inherited XBL reservation is replaced by the 2 MiB no-map range at `0x85d00000`.
- PM8998 LDO1: `regulator-boot-on` is retained at its existing 880 mV setting.

The native five-board/two-panel matrix is composed by compiling the five board DTBs and two panel DTBOs, then applying each panel overlay to each board with `fdtoverlay`. The CI no longer asks Kbuild for composite DTB targets that do not exist in the source tree.
