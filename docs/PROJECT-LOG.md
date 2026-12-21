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
