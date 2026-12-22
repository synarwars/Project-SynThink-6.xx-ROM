# Project SynThink 6.xx ROM

Linux 6.18 kernel development for Xiaomi POCO F1 (beryllium), based on [SDM845 mainline Linux](https://gitlab.com/sdm845-mainline/linux). Android 13 / ArrowOS 13 compatibility is under development, not verified.

## Supported hardware

- Xiaomi POCO F1 (beryllium): experimental board and panel work.
- Five board revisions are tracked; the upstream EBBG and Tianma panel trees alone do not establish full board support.

## Getting started

- [Kernel branch](https://github.com/synarwars/Project-SynThink-6.xx-ROM/tree/kernel-6.18)
- [Build workflows](https://github.com/synarwars/Project-SynThink-6.xx-ROM/actions)
- [Five-board DTB inventory](docs/BERYLLIUM-FIVE-DTB.md)
- [Project log](docs/PROJECT-LOG.md)
- [Third-party notices](THIRD_PARTY_NOTICES.md)

## Development status

See the kernel branch for current build configuration and experimental DTB outputs. BakaSU and LZ4 1.11.1 integration are not verified. No claim of bootability or vendor compatibility is made. Do not flash raw CI artifacts.

## Upstream and licensing

The Linux kernel is distributed under its upstream license; see [COPYING](COPYING) and [LICENSES](LICENSES). Preserve upstream notices and consult [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

---

## Historical build notes

# Project SynThink 6.xx ROM

Target: POCO F1 (beryllium), Android 13 / ArrowOS 13 compatibility investigation, Linux 6.18.2.

## Current verified state

- Kernel source snapshot: `8f94c99f8735d4746208ef26c3246b8008f251b1`.
- Latest successful compile: GitHub Actions build **#52** ([run 50943622875](https://github.com/synarwars/Project-SynThink-6.xx-ROM/actions/runs/50943622875)).
- Clang 18.1.8; kernel release `6.18.2-sdm845-g8f94c99f8735-dirty`.
- ARM64 Image and both upstream beryllium panel DTBs compiled. `CONFIG_MODULES=y`, `CONFIG_MODULE_UNLOAD=y`, and `Module.symvers` generated. The selected config currently builds no loadable `.ko` drivers.
- Build #52 artifact contains 31 files and is **10,170,843 bytes** (about 9.7 MiB), down from the oversized 756,578,215-byte #42 artifact. The previous module-staging tree is no longer uploaded. Artifact SHA-256: `bee58630454cae48eddd7bc1cd8f46c65d3029f7e5c5bf5fc41a521f9f083056`.
- ccache reported 2,414 hits / 2,415 cacheable calls (99.96%); this was effectively a cached verification, not a fresh full recompilation.
- The build confirms two upstream panel DTS variants only: EBBG and Tianma. It does not establish the five vendor board-ID variants.

## Latest engineering follow-up

A historical successful SynThink Linux 5.4.302 boot log for Beryllium MP v2.1 reports a working ramoops backend at `0xb0000000` with size `0x600000` and a kernel command-line `ramoops_memreserve=4M`. The same log identifies the active display as Tianma. This is useful device-specific evidence, but it is **not** permission to copy that address into Linux 6.18: the exact firmware/secure-world memory ownership and every vendor board variant still need verification.

Added an artifact-only workflow, [Audit beryllium DTB memory reservations](.github/workflows/audit-memory-map.yml), and `scripts/audit-ramoops-candidate.py`. It downloads an existing kernel artifact (run #52) and checks whether the historical candidate range overlaps fixed `/reserved-memory/reg` entries in both DTBs. Audit run [#1](https://github.com/synarwars/Project-SynThink-6.xx-ROM/actions/runs/50944793660) **passed**: no fixed reserved-memory overlap was found for `0xb0000000..0xb0600000` in either EBBG or Tianma DTB. The report is artifact `beryllium-6.18-memory-audit` (672 bytes). It does not compile the kernel or alter either DTB. This is only a collision screen: the upstream DTB exposes a zero-sized `/memory@80000000` placeholder, so the usable DRAM extent is not established here; firmware/secure-world ownership and bootloader carveouts remain unverified. Do not enable ramoops from this result.

## Module configuration correction (queued for CI verification)

A second review of the Build #52 job log found why its module list was empty: the workflow merged `sdm845.config` into a newly created empty `.config`, then ran `olddefconfig` while `CONFIG_MODULES` was still unset. The fragment contains legitimate `=m` requests (including Beryllium touchscreen and other SDM845 drivers), but Kconfig resolved them away before the workflow enabled module support later. Thus Build #52 proved the module framework could be enabled, but did **not** test the fragment's intended module selections.

Commit `2c4115d` corrects the order: initialize with `allnoconfig`, enable `MODULES`/ `MODULE_UNLOAD`, then merge `sdm845.config` and run its normal Kconfig resolution. The touch-driver gate now accepts either built-in (`=y`) or module (`=m`) selection. This change intentionally does not enable `CONFIG_MODVERSIONS`, sign modules, or package proprietary modules: the exact ArrowOS 13 vendor ABI and signing policy are not yet established. The new CI run must confirm the final module config, non-empty `.ko` list where modules are selected, and a successful build before any compatibility claim.

## Not bootable / not flashable

No Android boot image is packaged. Vendor ramdisk and boot header, ArrowOS 13 vendor ABI, exact board-ID mapping, firmware/HAL compatibility, secure memory ownership, and physical-device boot remain unverified. **Do not flash the raw CI artifact.**

## Upstreams and licensing

- Kernel: https://gitlab.com/sdm845-mainline/linux
- Android device configuration candidate: https://github.com/aospm/android_device_generic_sdm845
- AOSPM local manifests: https://github.com/aospm/android_local_manifests
- AOSP manifest: https://android.googlesource.com/platform/manifest

AOSPM is inactive; its device configuration is not proof of Android 13 or Linux 6.18 compatibility. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). The manifest in this repository references upstream projects; it is not a full source mirror or a complete ROM source checkout.

## Next gates

1. Collision audit completed: no fixed reserved-memory overlap on either panel DTB. Keep ramoops disabled until the actual DRAM extent and firmware/secure-world ownership are proven.
2. Compare actual beryllium vendor board IDs and memory reservations against both upstream DTS files; do not infer five board variants from two panel DTBs.
3. Establish the exact ArrowOS 13 boot image format, vendor ramdisk, boot header and module ABI before packaging. Current config has no module versioning and artifact contains no `.ko` files.
4. Integrate only drivers/configuration supported by the actual vendor interface, then test boot on physical EBBG/Tianma hardware.
5. Package a flashable image only after the above checks and recovery/rollback path are verified.

Full progress and corrections: [docs/PROJECT-LOG.md](docs/PROJECT-LOG.md).

### Follow-up: build #53 failed before compilation
- Run 50945351892 failed at the CONFIG_PSTORE_RAM=y check during Configure. The allnoconfig baseline changed more than module support; the precise missing dependency has not been established.
- Workflow commits eae74dc and 6b0bd30 restore the #52 sdm845.config baseline and reapply the fragment's explicit =m requests after enabling MODULES, before final olddefconfig. This is a new CI test, not a verified fix. Check the resolved config, module list and build result. No vendor ABI or boot compatibility is established.

### Module artifact packaging follow-up
- Commit 35f9247 packages installed modules and metadata in kernel-modules.tar.gz, excluding build/source links; the previous workflow staged modules but did not upload them. The module list now also recognizes compressed .ko files.
- This is a test artifact, not a vendor module bundle or flashable image. CI verification is pending; no ABI compatibility is claimed.

## Five-board DTB work

[Board source inventory and port gates](docs/BERYLLIUM-FIVE-DTB.md): five downstream reference trees identified (P0 v2, P0 v2.1, P1 v2.1, P2 v2.1, MP v2.1). Board IDs 60, 60, 61, 62, 69 are decimal; the two P0 revisions share an ID. The existing 6.18 build still produces only two upstream panel DTBs. Porting and bootloader matching remain incomplete; do not flash.

## DTB follow-up: XBL reservation

- Builds #54 and #55 completed successfully; #56 failed at module staging. These results do not establish bootability.
- Workflow commit d441956 backports the upstream Beryllium XBL reservation change (upstream 511c4fea3270) for testing: replace the inherited XBL region with a 2 MiB no-map region at 0x85d00000. This is firmware-dependent, not a substitute for five board ports. Source: https://kernel.googlesource.com/pub/scm/linux/kernel/git/stable/stable-queue/+/d0b660b9f966006e9f4df6d9a0a61af4e2655522/releases/6.18.63/arm64-dts-qcom-sdm845-xiaomi-beryllium-extend-the-xb.patch
- Runs #57 and #58 are testing this change; inspect their results before treating it as verified. Five board DTBs remain incomplete; current build still targets the two upstream panel trees. No flashable image.
