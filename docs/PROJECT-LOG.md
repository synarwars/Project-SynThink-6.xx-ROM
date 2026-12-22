# Project work log

## Standing instructions
Record each change, results, failures and next steps in this repository. Reuse previously supplied files and logs where accessible; do not ask the user to upload them again. Do not claim unavailable files were recovered or tests passed without evidence.

## Previous 5.15 work (historical notes)
Device: Xiaomi POCO F1 / beryllium. ROM: ArrowOS Android 13 (June–December builds). Previous 5.15 attempts did not reach the home screen; latest reports stuck at POCO logo. Recovery logs and boot.img were previously supplied in chat. Earlier troubleshooting included console-ramoops, pmsg-ramoops, console-515, pmsg-515, recovery_log and kernel debug logs; exact contents are not reproduced here. User reported empty last log and recovery paths sometimes missing.
- Check RAMOOPS reservation, continuous splash and panel configuration, correct DTB packaging and GPU/vendor compatibility (DRM/MSM vs KGSL).
- Five board variants requested (IDs 60/61/62/69 mentioned); Tianma/EBBG panels and NVT/FTS touch.
- AnyKernel packaging must include all required DTBs. Avoid assuming boot success from a green build.
- Prior ROM archive reference: https://github.com/synarwars/SynThink-5.10/releases/download/Arrosos13/source-romarrow13.zip
- Existing 4.9 baseline: https://github.com/synarwars/SynThink-Kernel
- 4.19 project: https://github.com/synarwars/SynThink-4.19

## 6.18 project
- Upstream snapshot SDM845 6.18.2 imported to kernel-6.18; import action 50899102353 succeeded. First shallow push failed with missing expected object.
- Beryllium Tianma and EBBG DTS and corresponding Novatek/FocalTech nodes present in snapshot. This is mainline, not verified Android vendor compatible.
- Validation workflow added: validate-beryllium.yml, action 50899790460. Check its result before proceeding.
- Pending: audit source, board IDs, Android vendor compatibility, driver and boot image integration, ROM source and boot testing. No claim of a flashable build.

## Validation result and next build
- Action 50899790460 completed successfully: sdm845.config and Tianma/EBBG DTBs compiled. This is not a boot test.
- Added .github/workflows/build-beryllium.yml to compile Image, modules and DTBs from kernel-6.18; output is a test artifact, not a flashable boot image. Check the new run before proceeding.

## 5.15 reference: preserve before porting
- Historical target: beryllium, ArrowOS Android 13 (June–December builds), vendor/boot compatibility must be established separately from mainline SDM845.
- Previous 5.15 builds stopped at POCO logo; no confirmed successful boot. Do not treat a successful compilation as boot success.
- Earlier work requested board-specific DTS and common DTSI, memory map comparison, correct DTB packaging in AnyKernel, safe ramoops reservation, continuous splash and panel checks, GPU/vendor path comparison (DRM/MSM versus KGSL). Board IDs mentioned: 60/61/62/69; five variants requested, exact mapping not verified.
- Earlier supplied logs: console-ramoops.txt, pmsg-ramoops.txt, console-515.txt, pmsg-515.txt, console-ramoops-0, pmsg-ramoops-0, recovery_log.txt, kernel debug dmesg and boot.img. User reported empty last log and missing paths in recovery. These are references only; file contents have not been copied into this repository by this entry.
- ROM source reference: https://github.com/synarwars/SynThink-5.10/releases/download/Arrosos13/source-romarrow13.zip
- Before claiming compatibility, compare actual boot image layout, board DTBs, vendor interfaces and kernel config against known working 4.9 baseline. Do not reuse unverified memory reservations or assume mainline drivers provide Android vendor ABI.

## 6.18 build failure and retry
- Run 50900425881 failed at vmlinux link: undefined devm_regmap_add_irq_chip, regmap_irq_get_domain and regmap_irq_get_virq, from MAX77705 MFD/charger.
- MFD_MAX77705 lacks a REGMAP_IRQ selection in the imported source. REGMAP_IRQ is hidden, so forcing it via scripts/config alone is insufficient.
- Updated build-beryllium.yml to add select REGMAP_IRQ to MFD_MAX77705 in the temporary checkout before configuration; assert CONFIG_REGMAP_IRQ=y after olddefconfig. This is a CI-only patch, not yet applied to kernel-6.18 source branch.
- Retry is triggered by workflow change. No successful kernel Image or boot test confirmed yet.

## 6.18: link passed, DTB validation and build acceleration
- Run 50903069486: vmlinux linked and Image generated; failed at the Tianma DTB existence check after generic dtbs target. Not a boot test.
- Established build environment (must remain consistent across config, compile, DTB and modules_install): pinned Clang/LLVM 18 + LLD 18; `CC="ccache clang"`; `LLVM=1 LLVM_IAS=1`; `make sdm845.config`; `make -j$(nproc) Image modules dtbs`; no LTO initially. ccache uses `CCACHE_DIR="$HOME/.ccache"`, `CCACHE_MAXSIZE=3G`, `CCACHE_COMPRESS=1`, `CCACHE_COMPRESSLEVEL=1`, `CCACHE_BASEDIR="$GITHUB_WORKSPACE"`, `CCACHE_COMPILERCHECK=content`; set `KBUILD_BUILD_TIMESTAMP=""`; run `ccache -z` before compilation and `ccache -s` after. Actions cache persists `~/.ccache`. Explicit Tianma/EBBG DTB targets and the existing REGMAP_IRQ CI workaround remain.
- Check next run for compiler compatibility, DTB output, cache statistics and artifacts. Cache speedup and boot compatibility are not yet verified. Mainline DTBs are not a complete Android vendor port; output remains non-flashable.

## 6.18 DTB audit follow-up
- Rechecked source Makefile: only Tianma and EBBG DTB targets exist. DTS model/compatible distinguish panels; no verified mapping to five requested board variants (60/61/62/69).
- sdm845.config is a multi-device mainline fragment: DRM_MSM=y, panel drivers built in, Novatek touch requested as module. This is not evidence of Android vendor compatibility.
- Workflow commit 6a7b03047e42fd8cdfe062da8d79800fd26af449 adds compiled DTB model/compatible and SHA256 checks, decompiled DTS and selected final config settings to artifact out/audit/. This is an audit, not five new DTBs or a bootable image. New run pending verification.
- Next: compare actual board IDs and memory map with working 4.9 baseline; identify required vendor interfaces and module loading before boot image packaging. Do not flash the test artifact.

## DTB audit: build 50909189880
- Build completed successfully, including DTB audit and artifact upload. No boot test performed.
- Both panel DTS files include common DTSI with qcom,board-id = <69 0> and qcom,msm-id = <QCOM_ID_SDM845 0x20001>. Do not equate panel count with board count.
- Commit e7ba49550ce199a24580712f5b4c6b9fce7c3f61 extends CI audit to print board and MSM IDs and dump reserved-memory reg cells per DTB. New run pending.
- Attempt to access 4.9 baseline DTS via expected paths returned 404; baseline comparison remains incomplete. Need actual source layout and verified board mapping before changing IDs or memory reservations. No flashable image produced.

## 6.18 persistent logging preparation
- Run 50909672228 completed successfully; artifact beryllium-6.18-test-kernel (6,176,936 bytes) uploaded. Build success only; not a boot test.
- Commit 60fdd2fd43914342dae1143f1d689071e23f735c enables PSTORE, PSTORE_RAM, PSTORE_CONSOLE and PSTORE_PMSG in the CI test config and checks final Kconfig values. Build pending. No physical RAM address or reserved-memory node has been assigned: validate against the device memory map first.
- Common DTSI uses board-id <69 0> for both panels. Five board variants remain unverified. Attempted 4.9 baseline access returned 404; no board IDs or memory map copied from it.
- Next: verify CI config and inspect actual reserved memory; establish board mapping and Android vendor ABI before boot packaging. Persistent logging will not work without a valid backend and reserved memory.

## 6.18: persistent logging build and module staging
- Run 50909981329 succeeded; artifact 17485362258 contains Image, two panel DTBs, config and audit. PSTORE configuration checks passed. No boot test.
- Commit 41a9ecf2351f50fd59e14d1936245336fa5343c5 adds modules_install staging and a module list to the test artifact. Check the new run for success. Modules are not yet integrated into Android vendor or a boot image.
- Next: validate module ABI and load order against the actual Android vendor, board mapping and reserved memory. No ramoops address or flashable image is verified.

## 6.18: module staging failure and correction
- Run 50910501878 failed after Image and both DTBs compiled. modules_install returned successfully, but the subsequent test for modules.order under the installed directory failed. Artifact upload was skipped.
- Commit 75e5bb4f98aac428d58d181d0ed2135f75e92541 checks the installed directory and counts .ko files instead; requires nonempty modules when final config selects =m. This is not yet verified by CI.
- Commit 2e277a5e284f7852c4fa762730dc18060b99fccd adds final module config audit and copies build-tree modules.order when present. New build triggered by workflow changes.
- Still pending: verify CI output, compare Android vendor ABI and board mapping, and validate reserved memory before boot packaging. No flashable image or boot success confirmed.

## CI correction follow-up
- Run 50910501878: modules_install succeeded, but modules.order was not present at the assumed installed path; upload skipped.
- Commit 75e5bb4 attempted to fix validation; run 50910997990 failed at workflow startup because a text replacement accidentally duplicated YAML content. Commit ed742c4 repairs the staging section. Check the next run; no success claimed yet.
- Commit 2e277a5 adds module config audit, now placed in the DTB audit step. Module staging is not vendor integration. No flashable image yet.

## YAML repair
- Run 50911079628 failed before job creation: duplicated trailing workflow content remained after the first repair. Commit 333ed62aeeb6c09b2e516ef45549515f225eeca6 removes the duplicate tail. Verify the next run before claiming success.

## 6.18: Android IPC configuration
- Run 50911151655 succeeded, artifact 17484777599. Zero loadable modules selected; ccache hit 99.94% of cacheable calls.
- Commit 4d9778c86527c72387eac46ca2f873e84eb8f085 enables Android Binder IPC and binderfs, with binder,hwbinder,vndbinder device names, and checks the final config after olddefconfig. This is a test configuration, not proof of Android 13 boot compatibility.
- Still pending: vendor ABI and device-tree comparison, verified memory map, boot image integration and hardware testing. Do not flash the raw test artifact.

## Binder prerequisite follow-up
- Run 50911526035 failed at Configure: CONFIG_ANDROID_BINDER_IPC was not retained by olddefconfig. Build and artifact upload were skipped.
- Binder Kconfig depends on MMU and NET. Commit 0b2e272 enables NET, UNIX and INET before the Binder settings. This addresses a likely missing prerequisite; the next CI run must confirm it.
- No bootable image has been produced or tested. Vendor ABI, board mapping and reserved-memory validation remain pending.

## Successful Binder build and Android audit
- Run 50912284067 succeeded, artifact 17487268126. Binder configuration survived olddefconfig; Image and both DTBs built, module staging and DTB inspection passed. This is not a boot test.
- Commit 31d7755 adds android-config-audit.txt to the artifact, reporting final settings for IPC, security, namespaces, storage and DMA heaps. Missing entries may be disabled or unavailable; audit is informational, not a vendor ABI validation.
- Next: inspect audit results and compare with actual ArrowOS 13 vendor requirements; establish board mapping and safe reserved memory before packaging. Do not flash the raw artifact.

## Android baseline follow-up
- Run 50915536305 succeeded. Its audit reports CGROUPS, BPF_SYSCALL, TMPFS, SECURITY_SELINUX, EXT4_FS and BLK_DEV_DM absent or disabled. Binder, seccomp, F2FS and DMA heaps were enabled.
- Commit 54e4d6b requests Android filesystem, cgroup, SELinux and device-mapper settings before olddefconfig. Check the next audit for resolved dependencies; these settings are not yet validated against ArrowOS vendor.
- No flashable boot image or hardware boot verification yet.

## Android baseline: run 50915979488
- Build succeeded; artifact 17488931525 contains Image, two panel DTBs and audit. Not flashable.
- Final config retains Binder, cgroups, BPF, ext4, F2FS, device mapper and DMA heaps. SELinux was not retained; Kconfig requires AUDIT in addition to SECURITY_NETWORK, NET and INET.
- Commit 6d6d72fc6213222ff06c880f79336b1096061a5e requests AUDIT and AUDITSYSCALL and checks SELinux after olddefconfig. Next build must verify.
- Cache hit 229/2107 (10.87%); cache saved. Two DTBs are not proof of five board variants. Vendor ABI, reserved memory and boot image remain unverified.

## 6.18: SELinux verified in CI configuration
- Run 50919361960 succeeded; artifact 17490481181 (8,823,393 bytes). SELINUX=y, AUDIT enabled by configuration, Binder, cgroups, BPF, ext4, F2FS and DM_VERITY retained. USER_NS and ION not set or unavailable; DMA heaps enabled. This is not a vendor ABI validation.
- ccache: 230/2136 cacheable calls hit (10.77%); cache saved.
- Commit 8b9eb2b adds required baseline gates after olddefconfig. Next CI must verify these gates.
- Still pending: actual vendor interfaces, board mapping, safe reserved memory and boot image integration. No flashable image or successful boot confirmed.

## 6.18: reserved-memory audit
- Run 50919361960 succeeded, SELinux and Android baseline enabled. Cache hit 10.77%.
- Added mandatory post-olddefconfig checks for cgroups, BPF, storage, DM verity, audit and SELinux (8b9eb2b).
- Added CI audit of fixed reserved-memory ranges for each compiled DTB, reporting overlaps and nodes without fixed reg. It does not establish hardware safety or compare against vendor memory maps. Check next run.
- No new ramoops reservation, board IDs or boot image added. Vendor ABI and board mapping remain unverified; artifact is not flashable.

## 6.18: memory audit result
- Run 50923263594 succeeded, cache hit 2134/2136 (99.91%). No overlaps reported in fixed reserved-memory ranges of either panel DTB. mpss-metadata and fastrpc have no fixed reg; dynamic allocation and vendor compatibility remain unverified.
- Commit 178c334 adds CI rejection of overlapping or zero-sized fixed ranges. Await next build; this checks internal consistency only, not hardware safety.
- No ramoops address assigned. Board mapping, vendor ABI and boot image integration remain pending. Test artifact is not flashable.

## 6.18: provenance and integrity
- Run 50923760938 succeeded for 178c334 (fixed reserved-memory overlap and empty-range gates).
- Commit d7b0413 adds kernelrelease, source commit, run ID, compiler version and SHA-256 checksums for Image, DTBs, config and Module.symvers to the audit artifact.
- This improves traceability only. Check the next CI run; no hardware boot or vendor ABI compatibility has been established. Raw artifacts are not flashable.

## 6.18: build 24 checksum correction
- Run 50924313251 failed at checksum recording, after kernel and DTB compilation. Module.symvers was absent; no artifact was uploaded.
- Commit 1d24562 makes Module.symvers optional for checksum recording and reports its absence. Image, DTBs and config remain mandatory. Verify next run.
- No hardware boot test or vendor ABI validation has been performed. Do not flash test outputs.

## 6.18: source provenance correction
- Commit f1e679c records both the workflow commit and actual checked-out kernel source commit. The workflow checks out kernel-6.18, not main; these revisions can differ.
- Build 25 was in progress when checked. Build 24 failed because Module.symvers was absent; commit 1d24562 handles that case. No boot test or vendor integration has been verified.

## 6.18: build 26 and source pin
- Run 50924834640 succeeded; artifact 17492270050 (8,825,564 bytes). Cache hit 2135/2136 (99.95%).
- Kernel source 8f94c99f8735d4746208ef26c3246b8008f251b1. Commit c6a9110 pins checkout to this tested snapshot for reproducibility; update the pin explicitly when advancing the kernel branch.
- Audit confirms Binder, SELinux, storage, DMA heaps and pstore enabled. USER_NS and ION not set or unavailable. No Module.symvers; no loadable modules selected. Vendor ABI, five-board mapping and boot image remain unverified. Artifact is not flashable.

## 6.18: boot handoff audit
- Commit 5c008c0 adds a CI audit of compiled DTB root and chosen properties, bootargs, stdout-path, board/MSM IDs and panel DTB count. Reports are stored under out/audit/handoff/.
- This is diagnostic only: two upstream panel trees are expected, not five verified vendor board variants. No board IDs, memory addresses or boot images were fabricated.
- Workflow run for this commit was not yet visible at the time of checking. Verify the next run and inspect handoff reports. Vendor ABI, board mapping, reserved memory safety and boot packaging remain pending. Do not flash test outputs.

## 6.18: build 28 and Image header check
- Run 50925917076 (#28) succeeded, artifact 17490484724. This verifies compilation and handoff audit only, not boot.
- Commit 853b5a2 adds ARM64 Image magic and header field inspection; reports file size, text offset, image size and flags in out/audit/image-header.txt. Next CI must verify this step.
- Android boot header, vendor ramdisk, five board variants and vendor ABI remain unverified. No boot image is packaged. Do not flash test artifacts.

## 6.18: build 29 failure and correction
- Run 50926282343 (#29) failed at Image header validation; compilation and DTB checks completed, artifact upload skipped.
- The Python byte literal contained an escaped backslash instead of the intended magic byte. Commit 9a9caac uses bytes.fromhex('41524d64') and fixes report newline escaping. This is a CI validation correction, not a kernel boot fix.
- Run 50926633360 (#30) was queued when checked. Verify its result before claiming success. Vendor ABI, board mapping, boot image and hardware testing remain pending. Do not flash test outputs.

## 6.18: build 30 and Android baseline
- Run 50926633360 (#30) succeeded, including Image header, DTB, handoff and provenance checks. This is a build result, not a boot test.
- Commit 0783af4 explicitly enables and checks SECCOMP, SECCOMP_FILTER and FS_ENCRYPTION after olddefconfig, for Android userspace compatibility. Verify the next workflow run.
- The source remains pinned to 8f94c99f8735d4746208ef26c3246b8008f251b1. Two upstream panel DTBs are not a verified five-board mapping. Vendor ABI, ramdisk and boot image integration remain unresolved. Do not flash the test artifact.

## 6.18: build 31 and platform driver audit
- Run 50927018741 (#31) completed successfully. This confirms the CI build and baseline config gates, not hardware boot.
- Commit 08195c7 adds an informational platform-driver-config report covering storage, display/GPU, firmware/power, remoteproc and input. The report distinguishes enabled values from unset/unavailable but cannot establish vendor ABI compatibility.
- Next: verify the new CI report; compare against actual ArrowOS 13 vendor requirements, establish board mapping and memory safety, then integrate a verified boot image. Two upstream DTBs are not five verified boards. Do not flash test artifacts.

## 6.18: build 32 and platform driver requests
- Run 50927473398 (#32) succeeded. Its config audit showed UFS/MMC, MSM DRM, Qualcomm firmware/power and remoteproc symbols not set or unavailable; this does not distinguish missing symbols from disabled ones.
- Commit 4ffb489 requests upstream SCSI/UFS, MMC, Qualcomm firmware/power, remoteproc, MSM DRM and SPI options before olddefconfig. The next run must show which requests actually survive Kconfig; dependencies may prevent some from being enabled. No vendor drivers were ported by this change.
- Next: inspect resolved config and build results, then compare actual vendor interfaces and board mapping. Boot image and hardware compatibility remain unverified. Do not flash test artifacts.

## 6.18: build 33 and Qualcomm prerequisites
- Run 50927843262 (#33) succeeded. UFS core/platform, MMC, remoteproc and SPI are enabled; Qualcomm UFS, MSM DRM, SCM/RPMH, Q6V5 PAS, RPMSG and touchscreen are not set or unavailable in the resolved config.
- Commit 4b093c0 requests ARCH_QCOM and mailbox, clock, interconnect and regulator prerequisites before the existing driver requests. This is a test of Kconfig dependencies, not a vendor driver port. Verify the next run and its platform-driver-config report.
- Remaining: vendor ABI and board mapping, boot image integration and hardware validation. No flashable image has been verified; do not flash test artifacts.

## 6.18: build 34 and SMEM dependency chain
- Run 50929621134 (#34) succeeded. UFS Qualcomm, MSM DRM, SCM, RPMH and RPMHPD are enabled in the resolved config. Q6V5 PAS, RPMSG, GLINK SMEM and touchscreen were still unset or unavailable.
- Commit bcad006 enables HWSPINLOCK, HWSPINLOCK_QCOM and QCOM_SMEM before the existing transport requests. Upstream Kconfig requires HWSPINLOCK for QCOM_SMEM; GLINK SMEM and Q6V5 PAS depend on SMEM. Added post-olddefconfig checks for the transport chain and INPUT_TOUCHSCREEN.
- Next: verify CI result, then inspect remaining device-specific input and vendor integration. This is upstream configuration, not proof of modem, display or vendor compatibility. Two upstream panel DTBs are not five verified board variants. No boot image is packaged; do not flash test artifacts.

## 6.18: build 35 and touchscreen configuration
- Run 50933628042 (#35) succeeded. QCOM_Q6V5_PAS, RPMSG and RPMSG_QCOM_GLINK_SMEM now resolve to y, along with the previously enabled storage, display and power options.
- The previous audit used TOUCHSCREEN rather than INPUT_TOUCHSCREEN. Commit deb428f explicitly requests INPUT_TOUCHSCREEN, TOUCHSCREEN_NOVATEK_NVT_TS and TOUCHSCREEN_EDT_FT5X06 and checks the resolved values.
- Upstream driver match tables contain novatek,nt36672a-ts (Tianma) and focaltech,ft8719 (EBBG), as used by the two upstream DTS files. Matching compatible strings do not prove hardware operation or vendor compatibility.
- Verify the next CI run. Five-board mapping, vendor ABI, firmware, boot image and hardware boot remain unverified. Do not flash test artifacts.

## 6.18: build 36 and compiled input/display audit
- Run 50935203059 (#36) succeeded. Resolved config has INPUT_TOUCHSCREEN, TOUCHSCREEN_NOVATEK_NVT_TS and TOUCHSCREEN_EDT_FT5X06 built in. Artifact 17496460965 contains test outputs only, not a flashable image.
- Commits a4574e2 and c249ade add a compiled DTB audit of panel, touch and related compatible strings and node status, with per-DTB reports under out/audit/input-display. This is informational; node status alone does not establish driver binding or hardware operation.
- Next: verify the new workflow run and inspect the reports. Two upstream panel DTBs remain distinct from the five unverified vendor board variants. Vendor ABI, memory map, boot image integration and hardware boot remain unverified. Do not flash test outputs.

## 6.18: build 38 and DT inventory
- Runs #37 (50936606618) and #38 (50936632806) succeeded. #38 emitted only audit headers for the filtered input/display report; no matching nodes were reported.
- Commit a3d5bc6 expands matching to node paths and additional display/GPU terms. Commit 2d7dec1 exports all compatible nodes per DTB and explicitly reports empty matches. This is diagnostic only; inspect the next run before drawing conclusions.
- Five-board mapping, vendor compatibility, safe memory map and boot image remain unverified. Test outputs are not flashable.


## 6.18: build 40 verified; DT inventory audit bug corrected
- Run #40 (50937048852) completed successfully. Kernel release: 6.18.2-sdm845-g8f94c99f8735-dirty; source snapshot: 8f94c99f8735d4746208ef26c3246b8008f251b1; clang 18.1.8.
- ARM64 Image size: 22,798,848 bytes; header magic, text offset 0x80000, image size 0x1630000 and flags 0xa passed the workflow check. Both upstream panel DTBs compiled. Artifact 17495957670 uploaded (9,914,051 bytes); ccache hit 2402/2404 cacheable calls (99.92%).
- Important correction: review found the compiled-node audit helper placed the DTB argument before the type argument for `fdtget -t s`. Because missing-property errors were caught as ordinary absent properties, this could produce an empty inventory while the step still passed. The run #40 filtered report is therefore not valid evidence that nodes are absent.
- Commit c3b3559 fixes option/argument ordering and makes an entirely unreadable compatible-property inventory fail the audit instead of silently passing. The next workflow run must verify actual compatible-node counts and panel/touch/GPU matches.
- Still not a bootable build: no Android boot image or vendor ramdisk is packaged, no verified vendor ABI or five-board mapping exists, and no hardware boot test has occurred. Do not flash the raw test artifact. No ramoops address has been assigned because the vendor memory map is not verified.


## 6.18: corrected DT inventory audit queued
- Commit c3b355930a6f04dcdddc4a048a086f0506322e36 fixes `fdtget` argument ordering; run #41 (50937678349) was triggered and is in progress. At last check, checkout was running and build/audit steps had not yet started; no result claimed.
- Commit eb13c47 records #40 and the audit correction. Commit 2dca0fc updates README status: CI kernel compilation is working, but no bootable ROM or flashable image exists; vendor ABI, board mapping, ramdisk and hardware boot remain unverified.
- Next gate: inspect #41's compatible-node inventory and ensure the corrected audit reports actual compatible properties for both compiled DTBs. Only then use those exact node paths/compatible strings to plan any DTS or driver changes.


## 6.18: build 41 DTB audit verified; module infrastructure follow-up
- Run #41 (50937678349) succeeded. Corrected audit read 282 compatible properties in each compiled DTB; no longer an empty false-negative inventory.
- EBBG: active touchscreen node `/soc@0/geniqup@ac0000/i2c@a98000/touchscreen@38` compatible `focaltech,ft8719`; active DSI panel `/soc@0/display-subsystem@ae00000/dsi@ae94000/panel@0` compatible `ebbg,ft8719`.
- Tianma: active touchscreen node `/soc@0/geniqup@ac0000/i2c@a98000/touchscreen@1` compatible `novatek,nt36672a-ts`; active DSI panel `/soc@0/display-subsystem@ae00000/dsi@ae94000/panel@0` compatible `tianma,fhd-video novatek,nt36672a`.
- Both DTBs expose active SDM845 MDSS/DPU, DSI and Adreno 630/GMU nodes. The alternate DSI controller is disabled in both. This is upstream DT inspection, not proof of actual panel/touch operation or exact vendor board matching.
- Resolved config audit confirms UFS/QCOM, MMC/SDHCI-MSM, DRM_MSM, SCM/RPMH, Q6V5 PAS, RPMSG GLINK SMEM and both touchscreen drivers are built-in (`=y`).
- Gap found: #41 staged zero `.ko` files and had no `Module.symvers`; the baseline config did not expose usable loadable-module support. This prevents meaningful preparation for proprietary vendor modules. Commit e3aa3c7 enables `MODULES` and `MODULE_UNLOAD`, adds hard config checks and reports module capability. It deliberately does not guess which vendor drivers should be `=m`.
- Next: validate build #42, inspect module support and repeat the DT audit. Five-board/vendor mapping, vendor ABI, boot image/ramdisk, ramoops physical reservation and hardware boot remain unverified. Raw CI artifacts are not flashable.


## 6.18: build 42 passed; module artifact cleanup
- Run 50938116119 (#42) completed successfully using kernel source 8f94c99f8735d4746208ef26c3246b8008f251b1. Kernel release: 6.18.2-sdm845-g8f94c99f8735-dirty; Clang 18.1.8.
- CONFIG_MODULES=y and CONFIG_MODULE_UNLOAD=y survived olddefconfig. MODPOST generated out/Module.symvers (SHA-256 20d3820aa1885044f77e6d0a83b1a9d6ddab0e74733f2bfb4b1e91560d64e047). No loadable drivers were selected as =m; this validates module infrastructure only, not vendor module integration.
- Image and both panel DTBs compiled. Image SHA-256 a7428d30eb99ebe8bc1a0301d3ce511df14f98c1da1e9ec2b3f27917de329ad7; EBBG DTB b667630eac79c4cd6d0419d2845f472266a7c669036ec85082291716f036de33; Tianma DTB a0457767990a0fa288f2554e39032dd7a38f804eb64645c9db690c0e71ca8fd2.
- Artifact 17497938903 uploaded at 756,578,215 bytes. Inspection found modules_install build/source symlinks caused the uploader to traverse the kernel source/build tree (107,526 files). Commit f54b060 removes those symlinks after modules_install and records module metadata separately to keep the next artifact focused. Verify the next run and artifact size.
- Still not a flashable boot image. Android vendor ramdisk/header, vendor ABI, exact board mapping, safe hardware memory reservations and device boot remain unverified. Do not flash this test artifact.


## CI follow-up: build 43 workflow syntax failure and repair
- Run 50942628192 (#43) failed before job creation (no job records), caused by an incomplete module-staging conditional introduced during artifact cleanup. No compilation was attempted.
- Commit 33ffa8a restores the complete CONFIG_*=m conditional while retaining removal of the build/source symlinks. The push should trigger #44; inspect its workflow result and artifact size before treating cleanup as verified.
- Build #42 remains the latest successful compile. No bootable image or hardware validation is available.


## CI artifact cleanup: follow-up not yet verified
- Commits f54b060, 33ffa8a and c083193 attempted to remove modules_install build/source symlinks from the artifact. Runs #43 (50942628192), #46 (50942698877) and #48 (50942741775) failed before job creation; GitHub returned no job records. The artifact cleanup therefore is NOT verified.
- Commit 775929f simplifies symlink removal to two separate find commands. No successful run for this commit has been confirmed yet. Do not report a reduced artifact or successful build based on this change.
- Build #42 remains the last confirmed successful compile. The 756,578,215-byte #42 artifact is still available, but it is a diagnostic artifact, not flashable.


## 6.18 CI repair: restore known-good workflow baseline
- Rechecked Actions through run #51. Runs #43–#51 show no jobs/check runs; #42 (50938116119) remains the last verified compile success. Do not describe the cleanup attempt as successful.
- The workflow had grown from 388 lines at the #42 workflow commit to 1,184 lines, with roughly 797 additions across retries. The successive cleanup edits made the workflow history difficult to validate; the current workflow is restored from the known-good #42 version rather than retaining unverified accumulated edits.
- Commit b8f9a99 keeps `modules_install` staging local to the runner and removes `out/module-staging/` from artifact upload. Only Image, two DTBs, config, Module.symvers, module lists and audit files are uploaded. This avoids archiving the staged tree and its build/source symlinks.
- A new CI run is required to validate the restored workflow and artifact size. No result is claimed yet.
- Follow-up audit: EBBG DTS uses `focaltech,ft8719`; current config requests `TOUCHSCREEN_EDT_FT5X06`. This is not an established driver match and must be resolved by inspecting actual source Kconfig/driver compatibles before any Android/vendor integration.
- No boot image packaging, vendor ABI match, safe ramoops reservation, board-ID mapping, or hardware boot is confirmed.


## 6.18 touchscreen driver compatibility audit
- Inspected the exact `kernel-6.18` branch source, not just upstream names. `edt-ft5x06.c` contains the OF match `focaltech,ft8719`; Kconfig symbol `TOUCHSCREEN_EDT_FT5X06` is wired to that driver in the touchscreen Makefile. Therefore the EBBG FocalTech node is matched by the selected EDT driver; the earlier concern that this was a mismatch is corrected.
- Inspected `novatek-nvt-ts.c`: it contains OF match `novatek,nt36672a-ts`, matching the Tianma DTB touchscreen node. `TOUCHSCREEN_NOVATEK_NVT_TS` is the requested driver symbol.
- This confirms source-level OF match coverage only. It does not establish firmware availability, GPIO/IRQ correctness on a specific board, input behavior, vendor ABI, or hardware operation.
- Build #52 (run 50943622875) was in progress at last check after checkout/cache restore; final build and artifact size still pending.


## 6.18: build 52 passed; artifact cleanup verified
- Run #52 (50943622875) completed successfully from workflow commit b8f9a996 and kernel source snapshot 8f94c99f8735d4746208ef26c3246b8008f251b1. Kernel release: 6.18.2-sdm845-g8f94c99f8735-dirty; Clang 18.1.8.
- Image size: 23,196,160 bytes. Image SHA-256: 46017768a578052330b68d7338d82ebe7b630c6401141f9038339eee9b821550. EBBG and Tianma DTB hashes remain b667630eac79c4cd6d0419d2845f472266a7c669036ec85082291716f036de33 and a0457767990a0fa288f2554e39032dd7a38f804eb64645c9db690c0e71ca8fd2. Module.symvers was generated; CONFIG_MODULES=y and CONFIG_MODULE_UNLOAD=y.
- Artifact 17499455821 contains 31 files and is 10,170,843 bytes, versus 756,578,215 bytes for #42. The module-staging tree is excluded. Artifact ZIP SHA-256: bee58630454cae48eddd7bc1cd8f46c65d3029f7e5c5bf5fc41a521f9f083056.
- ccache: 2,414 hits / 2,415 cacheable calls (99.96%); only one cache miss. This confirms the restored workflow and artifact cleanup; it is not a new source-level kernel feature or hardware test.
- Resolved platform config confirms UFS/QCOM, MMC/SDHCI-MSM, DRM_MSM, SCM/RPMH, Q6V5 PAS, RPMSG GLINK SMEM, Novatek and EDT touchscreen drivers are built in. No drivers are currently selected as loadable modules. Vendor module integration remains open.
- Compiled DTB audit confirms two upstream variants only. Vendor board mapping, vendor ABI, boot image/ramdisk, and hardware boot remain unverified.

## 6.18 memory-map follow-up: historical device ramoops evidence
- Retrieved the user's existing historical `dt2w-live(1).txt` boot log from the project Library. It identifies Linux 5.4.302-SynThink on "Xiaomi Technologies, Inc. Beryllium MP v2.1" and reports the active display parameter `dsi_tianma_fhd_nt36672a_video_display`.
- The same successful boot log reports `pstore: Registered ramoops as persistent store backend` and `ramoops: using 0x600000@0xb0000000`; the kernel command line includes `ramoops_memreserve=4M`. This is direct historical device evidence, more useful than guessing a generic address.
- Important limitation: this is a 5.4.302 boot log, not the current ArrowOS 13 vendor DTB or the 6.18 boot handoff. The log's printed reserved CMA pools do not establish all firmware/secure-world ownership. Do not add a ramoops node or reserve 0xb0000000 in 6.18 on this evidence alone.
- Added `scripts/audit-ramoops-candidate.py` and the manual workflow `.github/workflows/audit-memory-map.yml`. It downloads an existing test artifact (default #52) and checks candidate range 0xb0000000..0xb0600000 against fixed `/reserved-memory/reg` entries in both DTBs. It does not compile the kernel or change the DTBs. A no-overlap result is only a collision screen, not a safety approval.
- Next: run the artifact-only audit, then reconcile the candidate with vendor board DTS/DTB, full physical memory map, bootloader carveouts and secure-world reservations before enabling ramoops.

## Build efficiency decision
- Build #52's ccache result was 99.96% hits. Keep source/config builds separate from documentation and artifact audits. The new memory-audit workflow uses the already-uploaded artifact and does not invoke the kernel compiler.
- Do not start another full kernel build unless kernel source, resolved config, toolchain, or build dependencies materially change.


## 6.18 artifact-only memory audit executed
- The audit was executed automatically from the repository; GitHub Actions run #1, ID 50944793660, completed successfully: https://github.com/synarwars/Project-SynThink-6.xx-ROM/actions/runs/50944793660
- It downloaded the existing Build #52 artifact (run 50943622875); no kernel compilation occurred.
- Candidate range checked: `0xb0000000..0xb0600000` (6 MiB), based on the user's historical successful 5.4.302 SynThink ramoops log.
- Result for both EBBG and Tianma DTBs: no overlap with any fixed `/reserved-memory/reg` range. The report enumerates HYP, XBL, AOP, SMEM, QSEECom, camera, IPA, GPU, framebuffer and memory carveouts. Audit artifact: `beryllium-6.18-memory-audit`, artifact ID 17499267577, 672 bytes.
- Safety boundary: no-overlap is not proof of safe RAM. The compiled upstream DTS uses a `/memory@80000000` placeholder with a zero-sized reg; this audit does not establish actual DRAM bounds, bootloader dynamic carveouts, FDT header memreserve entries, or secure-world ownership. Therefore ramoops remains disabled and the candidate address is not approved for use.
- Workflow was updated to run on pushes limited to the audit workflow/script, while retaining manual dispatch. This lets the audit execute without user action and without triggering a kernel build.


## 6.18 boot compatibility audit from Build #52 artifact
- ARM64 Image header audit passes structurally: text_offset `0x80000`, image_size `0x1690000`, flags `0xa`; this only validates the ARM64 Image header, not Android boot.img compatibility.
- No Android boot image was packaged; vendor ramdisk, boot header, bootconfig, AVB, bootloader DTB handoff and physical boot remain unverified.
- EBBG and Tianma DTBs both expose `qcom,board-id = <0x45 0>` and `qcom,msm-id = <0x141 0x20001>`. These are the two compiled upstream panel DTBs, not a verified map of all vendor board revisions. Do not infer five board variants from this.
- Android-oriented config includes Binder/BinderFS, SELinux, seccomp, namespaces, overlayfs, dm-verity, F2FS/ext4, UFS/QCOM, MMC/SDHCI-MSM, DRM_MSM, QCOM SCM/RPMH, Q6V5 PAS, GLINK SMEM, Novatek and EDT touchscreen drivers; source/config presence is not proof of vendor HAL/firmware ABI compatibility.
- `CONFIG_MODULES=y`, `CONFIG_MODULE_UNLOAD=y`; `CONFIG_MODVERSIONS` is not enabled in the resolved config, and the artifact has an empty module list (no `.ko` payload). This is a material compatibility blocker if ArrowOS 13 relies on prebuilt vendor modules. Do not claim module ABI compatibility.
- Next engineering gate is to obtain/derive the exact ArrowOS 13 vendor boot/module expectations from the existing ROM source and compare them to this config. Only then decide which options must be built-in, which vendor modules are required, and whether module versioning/signing policy must match. No blind config changes or new kernel build until that comparison is grounded.


## 6.18 module-fragment ordering bug found and corrected in CI workflow
- Re-opened Build #52 job logs and the exact kernel Kconfig merge implementation. The workflow called `make sdm845.config` with no pre-existing `.config`; the merge script created an empty base, merged `arch/arm64/configs/sdm845.config`, then ran `olddefconfig`. At that point `CONFIG_MODULES` was unset, so all fragment `=m` selections were dropped. Enabling MODULES later in the workflow could not restore those dropped requests. This explains why #52 had `CONFIG_MODULES=y` but zero `.ko` files.
- Source inspection confirms the fragment requests Beryllium panel touch drivers as modules (`TOUCHSCREEN_NOVATEK_NVT_TS=m`, `TOUCHSCREEN_EDT_FT5X06=m`) as well as additional SDM845 drivers. The touchscreen Makefile maps those symbols to `novatek-nvt-ts.o` and `edt-ft5x06.o` respectively.
- Commit `2c4115d94fb9b93fe12ef50dad93f330c5131e71` changes workflow order: run `allnoconfig`, enable MODULES/MODULE_UNLOAD in the base config, then merge `sdm845.config`. The touch-driver check now accepts `=y` or `=m`, while platform transport dependencies remain required built-in.
- This is a CI configuration correction, not yet a verified build result. The workflow is configured to run from the push; inspect its run for module selections, actual `.ko` output and compilation result. Do not assume module ABI compatibility from successful module compilation.
- `CONFIG_MODVERSIONS`, module signing, vendor module packaging, and boot integration remain intentionally unresolved until the actual ArrowOS 13 vendor module ABI, symbol CRC expectations and signing policy are established. No Android boot image or flashable package is produced by this change.

### Follow-up: build #53 failed before compilation
- Run 50945351892 failed at the CONFIG_PSTORE_RAM=y check during Configure. The allnoconfig baseline changed more than module support; the precise missing dependency has not been established.
- Workflow commits eae74dc and 6b0bd30 restore the #52 sdm845.config baseline and reapply the fragment's explicit =m requests after enabling MODULES, before final olddefconfig. This is a new CI test, not a verified fix. Check the resolved config, module list and build result. No vendor ABI or boot compatibility is established.

### Module artifact packaging follow-up
- Commit 35f9247 packages installed modules and metadata in kernel-modules.tar.gz, excluding build/source links; the previous workflow staged modules but did not upload them. The module list now also recognizes compressed .ko files.
- This is a test artifact, not a vendor module bundle or flashable image. CI verification is pending; no ABI compatibility is claimed.

## Five-board DTB work

[Board source inventory and port gates](docs/BERYLLIUM-FIVE-DTB.md) (relative to repository root): five downstream reference trees identified (P0 v2, P0 v2.1, P1 v2.1, P2 v2.1, MP v2.1). Board IDs 60, 60, 61, 62, 69 are decimal; the two P0 revisions share an ID. The existing 6.18 build still produces only two upstream panel DTBs. Porting and bootloader matching remain incomplete; do not flash.

## DTB follow-up: XBL reservation

- Builds #54 and #55 completed successfully; #56 failed at module staging. These results do not establish bootability.
- Workflow commit d441956 backports the upstream Beryllium XBL reservation change (upstream 511c4fea3270) for testing: replace the inherited XBL region with a 2 MiB no-map region at 0x85d00000. This is firmware-dependent, not a substitute for five board ports. Source: https://kernel.googlesource.com/pub/scm/linux/kernel/git/stable/stable-queue/+/d0b660b9f966006e9f4df6d9a0a61af4e2655522/releases/6.18.63/arm64-dts-qcom-sdm845-xiaomi-beryllium-extend-the-xb.patch
- Runs #57 and #58 are testing this change; inspect their results before treating it as verified. Five board DTBs remain incomplete; current build still targets the two upstream panel trees. No flashable image.

## Follow-up: builds 57–58
- #57 failed at Configure; #58 failed at Stage kernel modules after modules_install succeeded. The shell find expression had double-escaped parentheses, causing a shell syntax error.
- Fixed shell escaping in workflow commit 6e67bd432ddbf320650888832f1f1bc03b02e8e9. A new run is needed to verify staging and later steps.
- Five board DTB ports remain pending; current output still contains only two upstream panel DTBs. No bootable or flashable image has been verified.

## Build 59 and next board audit
- [Build 59](https://github.com/synarwars/Project-SynThink-6.xx-ROM/actions/runs/50948164421) completed successfully, including module staging and artifact upload. This is a test kernel, not a verified boot image.
- Added scripts/audit-beryllium-reference.py and workflow checkout of vendor reference at 1caca3f39a192faeb5c4db761e21cfc6dabeaf2a. The next build inventories all five root DTS files, their hashes, explicit board IDs and direct includes into out/audit/vendor-reference.json.
- This is reference collection, not a five-board port. The five DTBs still need actual binding and hardware adaptation; two upstream panel DTBs remain the only compiled variants. No boot test has been performed.

## Builds 60–61: reference checkout repair
- Both runs failed before compilation at vendor reference checkout: KernelSU has no URL in .gitmodules.
- Workflow now fetches only the five pinned root DTS files over raw GitHub HTTPS, without checking out the broken submodule. This supersedes the initial submodules:false attempt. A new run is required to verify the download and audit.
- The reference audit does not port the boards. Five 6.18 DTBs and boot validation remain outstanding.

## Build 63 and board include inventory
- Build 63 completed successfully after switching to direct downloads of the five pinned root DTS files. Build 62 still used the broken checkout path.
- The workflow now also downloads the four board pinctrl files, four board DTSI files and audio overlay from the same pinned reference. The audit records their hashes and direct includes in vendor-reference.json. This is dependency inventory, not a port; transitive SoC includes and 6.18 bindings still require analysis.
- A new build is triggered for the expanded audit; its result is not yet verified. No five-board DTBs or flashable boot image have been produced.

## Build 65 and transitive include audit
- Build 65 (50949438729) completed successfully. It still compiles only the two upstream panel DTBs, not five board DTBs.
- Extended the reference audit to walk available local includes recursively and list unresolved includes per root. The fetched subset is not a complete vendor tree; unresolved includes may be standard kernel headers or additional vendor files. This is not a binding compatibility check.
- Next: inspect the new audit output and map board-specific differences against upstream 6.18 before implementing board trees. No flashable image or boot validation yet.

## Build 66 and expanded reference collection
- Build 66 (50949800709) succeeded. Its audit shows missing downstream SoC, display, camera, battery and common includes in the reference subset.
- Workflow commit 3a7128f fetches the first set of these pinned references; paths checked against the source. Commit c0bbd59 normalizes include paths for cross-directory traversal. The next build must verify the expanded audit.
- This is still reference collection, not a five-board 6.18 port. Remaining transitive dependencies, binding conversion and hardware validation are outstanding. Do not flash.

## Build 68 and five-board selection audit
- Build 68 (50950304178) succeeded, but still builds only the two upstream panel DTBs. Not flashable.
- The reference root files confirm P0 v2 and P0 v2.1 both use board-id <60 0> and share the P0 board and pinctrl includes; their SoC includes differ (sdm845-v2.dtsi vs sdm845-v2.1.dtsi). P1/P2/MP use 61/62/69 respectively.
- The audit now records root properties, shared IDs and P0 include differences. This is not a hardware port or proof of bootloader matching. The complete inherited matching tuple and downstream binding conversion remain unresolved.
- Next run must verify the updated audit. Five 6.18 board DTBs remain unimplemented; do not flash the current artifacts.

## Build 85: panel audit selection fix

Run 50985843064 failed in the final audit with "Expected ten panel DTBs, got 15". The glob also matched the five base board DTBs. Commit 4772826 selects the ten explicit board/panel combinations and checks each output exists and is nonempty. The five base DTBs remain included in the separate 15-output handoff count. A new CI run is required to verify the fix; no hardware boot or vendor compatibility is established.

## LZ4 host tool preparation

Added .github/workflows/lz4-host.yml to build upstream LZ4 v1.11.1 on the CI host, with archive SHA-256 verification. This is a separate manually dispatched workflow, not a replacement of the in-kernel LZ4 library or an Android binary. No execution result yet. Kernel API adaptation and integration into the main build remain outstanding.

The DTB root-match comparison was added in da61330; build #88 was in progress when checked. Five-board hardware port and BakaSU integration remain incomplete. Do not flash experimental artifacts.
