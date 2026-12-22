# Project SynThink 6.xx ROM

Target: POCO F1 (beryllium), Android 13 or newer, Linux 6.18, NVT and FTS touch, dynamic partitions and system_ext.

## Status
- Linux 6.18.2 kernel and the two upstream beryllium panel DTBs compile in GitHub Actions using the pinned source snapshot.
- Latest verified kernel CI build: #41 (workflow run 50937678349). Corrected DTB audit finds 282 compatible properties per panel variant and confirms the upstream panel/touch/GPU node paths. This is a compile/test artifact, **not a bootable ROM or flashable boot image**.
- Current follow-up: build #42 validates loadable-module infrastructure (`CONFIG_MODULES` and `CONFIG_MODULE_UNLOAD`) while repeating DTB checks.
- Not yet verified: ArrowOS 13 vendor ABI/module compatibility, actual device board mapping, vendor ramdisk/boot header integration, ramoops memory reservation, and hardware boot.
- Do not flash raw CI artifacts.

## Upstreams
- Kernel: https://gitlab.com/sdm845-mainline/linux (select and verify 6.18 revision before building).
- Android device configuration: https://github.com/aospm/android_device_generic_sdm845
- AOSPM local manifest: https://github.com/aospm/android_local_manifests
- AOSP: https://android.googlesource.com/platform/manifest

AOSPM is an inactive project; its device configuration does not establish compatibility with Android 13+ or Linux 6.18. See https://github.com/AOSPM.

## Integration gates
1. Pin an AOSP release and compatible device tree revisions; check build system compatibility.
2. Pin SDM845 6.18 revision, verify beryllium DTS and both touch controllers and panel variants.
3. Integrate kernel configuration, boot image, DTBs, firmware and Android HALs.
4. Validate dynamic partition layout, system_ext, fstab and AVB.
5. Build, then validate boot and hardware on both variants before release.

Full AOSP is a multi-repository source tree. Use repo manifests for upstream sources rather than committing generated outputs or proprietary firmware. A manifest alone is not a full source mirror. No flashable release is provided.


### Latest CI status: Linux 6.18.2 build #42
- Build #42 passed with Clang 18; Image and the EBBG/Tianma DTBs compiled, and Module.symvers was generated.
- Loadable-module infrastructure is enabled, but no drivers are selected as modules yet. Vendor module integration is still pending.
- The #42 diagnostic artifact was unusually large (about 756 MB) because module staging symlinks exposed the kernel source/build tree. The workflow now removes those symlinks before artifact upload; the next run must verify the smaller artifact.
- **Not flashable / not boot-tested.** Vendor ramdisk and ABI, board mapping, safe memory reservations, and hardware boot are not verified.
- Build #42: https://github.com/synarwars/Project-SynThink-6.xx-ROM/actions/runs/50938116119


### CI artifact cleanup follow-up
The attempt to reduce the 756 MB #42 artifact by removing module staging symlinks has not yet passed CI. Runs #43, #46 and #48 failed before job creation; a simplified cleanup was committed as 775929f, but its result is not confirmed. Build #42 remains the last verified successful compile. No flashable image or hardware boot test exists.
