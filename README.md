# Project SynThink 6.xx ROM

**Target:** POCO F1 (beryllium), ARM64 / Qualcomm SDM845.  
**Kernel line:** Linux 6.18.  
**Compatibility target:** Android 13 / ArrowOS 13; vendor compatibility is still under investigation.

## Current branch and build pipeline

All active work is on `kernel-6.18`. The main build workflow is [Build Linux 6.18 Beryllium kernel and five-board DTBs](.github/workflows/beryllium-dtbs.yml). The manual entry point is [build-beryllium.yml](.github/workflows/build-beryllium.yml). The separate DTB validation workflow uses the same pinned compiler and cache settings.

The pipeline currently:
- Uses pinned **Clang/LLVM 18 + LLD 18**.
- Uses `CC="ccache clang"`, `LLVM=1 LLVM_IAS=1`, and the ARM64 GNU cross prefix for required external tools.
- Starts from `make sdm845.config`, preserves the fragment's module requests, applies Android/SDM845 options, then resolves with `olddefconfig`.
- Uses persistent ccache at `$HOME/.ccache`, maximum 3 GiB, compression enabled at level 1, `CCACHE_BASEDIR=$GITHUB_WORKSPACE`, and `CCACHE_COMPILERCHECK=content`.
- Sets `KBUILD_BUILD_TIMESTAMP=""`; clears and reports ccache statistics around the build.
- Builds the ARM64 Image and modules, five Beryllium board DTBs, two panel DTBOs, and ten board/panel overlay combinations.
- Archives Image, DTBs/DTBOs, resolved config, module metadata/archive, checksums and build/audit reports.

Build commands use the established configuration:
```sh
make O=out ARCH=arm64 LLVM=1 LLVM_IAS=1 CC="ccache clang" CROSS_COMPILE=aarch64-linux-gnu- sdm845.config
make O=out ARCH=arm64 LLVM=1 LLVM_IAS=1 CC="ccache clang" CROSS_COMPILE=aarch64-linux-gnu- olddefconfig
make -j"$(nproc)" O=out ARCH=arm64 LLVM=1 LLVM_IAS=1 CC="ccache clang" CROSS_COMPILE=aarch64-linux-gnu- Image modules
```
The workflow compiles the seven native DTB/DTBO targets with the same variables, then composes the ten panel combinations using `fdtoverlay`. LTO is not enabled in this baseline.

## DTB status and limitations

The CI pipeline now generates a five-board/two-panel test matrix: five native board DTBs plus ten composed board/panel DTBs. These outputs are **experimental integration artifacts**, not yet proof of complete vendor board ports or bootloader selection. Revision-specific SoC, pinctrl, display, touch, power, memory and board-ID behavior still requires reconciliation with the actual device firmware and vendor DTBs. Do not flash experimental DTBs.

See [the five-board port inventory](docs/BERYLLIUM-FIVE-DTB.md) and [the project log](docs/PROJECT-LOG.md) for the engineering history and remaining port gates.

## Android and module compatibility

The resolved configuration requests Android-facing facilities including Binder/BinderFS, SELinux, seccomp, namespaces, overlayfs, F2FS/ext4, dm-verity, Qualcomm platform support, display and touch drivers. CI checks selected options after Kconfig resolution and records the final config.

This does **not** prove ArrowOS 13 vendor ABI compatibility. The exact vendor module list, `CONFIG_MODVERSIONS`/symbol CRC expectations, module signing policy and firmware/HAL interfaces must be established from the actual ROM/vendor build before claiming compatibility. A non-empty module archive alone is not proof of ABI compatibility.

## Boot image and hardware status

The current CI artifact contains a Linux ARM64 Image and diagnostic DTB/module outputs. It is **not a flashable Android boot image**. Android boot header/version, vendor ramdisk, bootconfig, AVB integration, vendor boot handoff, exact board mapping and physical-device boot have not been verified. Do not flash raw CI artifacts.

The historical ramoops candidate `0xb0000000..0xb0600000` was checked against static reserved-memory entries, but the usable DRAM extent and firmware/secure-world ownership are not established. Ramoops remains disabled; a no-overlap report is not safety approval.

## Required engineering gates

1. Complete and verify the five board-specific 6.18 ports against the actual vendor DTS/DTB and bootloader matching data.
2. Resolve panel, touch, pinctrl, regulators, power sequencing and memory reservations for each board/panel combination.
3. Establish the exact ArrowOS 13 boot image, vendor ramdisk, bootconfig, AVB and vendor module ABI/signing requirements.
4. Build the required vendor-compatible modules and package them only after symbol/version/signing compatibility is verified.
5. Produce a boot image and test it on the actual Beryllium hardware with a recovery and rollback path.

## Upstreams and licensing

- Kernel source: https://gitlab.com/sdm845-mainline/linux
- Android device configuration candidate: https://github.com/aospm/android_device_generic_sdm845
- AOSPM local manifests: https://github.com/aospm/android_local_manifests
- AOSP manifest: https://android.googlesource.com/platform/manifest

AOSPM is inactive; its device configuration is not proof of Android 13 or Linux 6.18 compatibility. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). The manifest in this repository is an integration input, not a complete ROM source mirror.


## BakaSU integration — kernel-6.18

BakaSU is pinned as a Git submodule at `KernelSU`; `drivers/kernelsu` links to its `kernel/` directory following the upstream setup layout. CI checks out the submodule recursively.

This Linux 6.18 port selects **Manual Hook** mode. It enables `CONFIG_KSU=y`, `CONFIG_KSU_MANUAL_HOOK=y`, and the input-handler auto hook. The LSM auto hooks for setuid and init.rc are disabled because BakaSU documents that they are unsupported on kernels >= 6.8. The corresponding `__sys_setresuid` and `read` hooks are patched manually, together with execveat, faccessat, stat and reboot hooks.

BakaSU pin: `fa2d5e6d9b12ad1afea5e3c36463aca3ef6b42cd`.  
Manager debug artifact: https://nightly.link/Baka-SU/BakaSU/workflows/build-manager/main/Manager-debug.zip

Source integration is not a boot or device validation. SUSFS is intentionally not enabled here; it requires a separate kernel-side compatibility patch set.
