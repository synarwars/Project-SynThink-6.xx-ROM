# Project SynThink 6.xx ROM

Target: POCO F1 (beryllium), Android 13 or newer, Linux 6.18, NVT and FTS touch, dynamic partitions and system_ext.

## Status
Initial source assembly, not a bootable ROM. No build or hardware validation yet.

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
