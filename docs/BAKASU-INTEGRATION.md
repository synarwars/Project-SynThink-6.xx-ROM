# BakaSU integration — Linux 6.18 / Beryllium

## Pinned source and build model

- Upstream: [Baka-SU/BakaSU](https://github.com/Baka-SU/BakaSU)
- Git submodule: `KernelSU`
- Pinned submodule commit: `fa2d5e6d9b12ad1afea5e3c36463aca3ef6b42cd`
- Kernel build: built-in root driver, not LKM
- Hook mode: Manual Hook
- Target branch: `kernel-6.18`, SDM845 / POCO F1 (beryllium)

The `drivers/kernelsu` symlink resolves to `../KernelSU/kernel`. The kernel build graph includes the BakaSU Kconfig and Makefile through `drivers/Kconfig` and `drivers/Makefile`. GitHub Actions checks out submodules recursively.

## Manual hooks in this tree

The manual hooks are guarded by `CONFIG_KSU_MANUAL_HOOK`:

| File | Hook |
|---|---|
| `fs/stat.c` | `ksu_handle_stat` for `newfstatat` and compat `fstatat64`; return hooks for `newfstat` and optional `fstat64` |
| `fs/exec.c` | `ksu_handle_execveat` and `ksu_handle_post_execveat` in `do_execveat_common` |
| `fs/open.c` | `ksu_handle_faccessat` in `faccessat` |
| `kernel/reboot.c` | `ksu_handle_sys_reboot` in reboot syscall |
| `kernel/sys.c` | `ksu_handle_setresuid` in `__sys_setresuid` |
| `fs/read_write.c` | `ksu_handle_sys_read` in `read`, guarded by `ksu_init_rc_hook` |

For kernel 6.8 and newer, BakaSU's integration reference requires explicit setresuid and sys_read hooks instead of its older LSM auto-hooks. This branch therefore disables the automatic setuid and init.rc hook options. The input auto-hook remains enabled; BakaSU documents it as conditionally required and normally applied automatically where the input handler supports it.

The SDM845 config fragment and CI-resolved configuration enable:

```text
CONFIG_KSU=y
CONFIG_KSU_MANUAL_HOOK=y
CONFIG_KSU_MANUAL_HOOK_AUTO_SETUID_HOOK=n
CONFIG_KSU_MANUAL_HOOK_AUTO_INITRC_HOOK=n
CONFIG_KSU_MANUAL_HOOK_AUTO_INPUT_HOOK=y
CONFIG_DEBUG_KERNEL=y
CONFIG_KALLSYMS=y
CONFIG_KALLSYMS_ALL=y
```

`CONFIG_KALLSYMS_ALL=y` provides the static symbol visibility expected by BakaSU without making unrelated SELinux symbol-export edits.

## Intentionally not enabled

- Tracepoint syscall redirect is not selected; this branch uses Manual Hook rather than assuming GKI 2.0.
- SUSFS is not enabled. BakaSU warns that SUSFS is no longer supported for Non-GKI kernels unless a separate compatible patch set is manually backported.
- The Manager APK is not a kernel source component and is not embedded into the kernel image. The user-provided debug Manager package is available at [Manager-debug.zip](https://nightly.link/Baka-SU/BakaSU/workflows/build-manager/main/Manager-debug.zip).

## CI and device validation

The CI workflow checks the pinned BakaSU submodule SHA, verifies that the drivers/kernelsu symlink resolves to KernelSU/kernel, checks the resolved Kconfig values after `olddefconfig`, and then builds the kernel. `CONFIG_KALLSYMS_ALL` requires both `CONFIG_DEBUG_KERNEL` and `CONFIG_KALLSYMS`. A green compile is still required to establish source/compiler/linker compatibility. It does not prove that the kernel boots on a POCO F1, that root access works on-device, or that the debug Manager is version-matched at runtime. Those require installation and testing on hardware with a recovery/rollback path.

## Upstream references

- [BakaSU build/integration guide](https://bakasu.org/guide/build)
- [BakaSU Manual Hook reference](https://bakasu.org/guide/manual-integrate.html)
- [BakaSU source setup script](https://github.com/Baka-SU/BakaSU/blob/main/kernel/setup.sh)
- [BakaSU Manager debug artifact](https://nightly.link/Baka-SU/BakaSU/workflows/build-manager/main/Manager-debug.zip)
