# Linux — Project SynThink

Linux 6.18 kernel development for Qualcomm Snapdragon 845 (SDM845).

## Devices

- Xiaomi Pocophone F1 (beryllium) — experimental
- Five board revisions and EBBG / Tianma panel combinations under development

## Project

- [Kernel source and active development](https://github.com/synarwars/Project-SynThink-6.xx-ROM/tree/kernel-6.18)
- [Build and validation workflows](https://github.com/synarwars/Project-SynThink-6.xx-ROM/actions)
- [Five-board DTB inventory](https://github.com/synarwars/Project-SynThink-6.xx-ROM/blob/kernel-6.18/docs/BERYLLIUM-FIVE-DTB.md)
- [Project log](https://github.com/synarwars/Project-SynThink-6.xx-ROM/blob/kernel-6.18/docs/PROJECT-LOG.md)

## Upstream

Based on [SDM845 mainline Linux](https://gitlab.com/sdm845-mainline/linux). Android 13 / ArrowOS 13 compatibility is a development target, not a verified capability.

## Status

Experimental. DTB compilation does not establish correct bootloader selection, power sequencing, memory reservations, or hardware boot. CI artifacts are not flashable boot images.

## License

Linux kernel licensing and notices: [COPYING](COPYING), [LICENSES](LICENSES), [third-party notices](THIRD_PARTY_NOTICES.md).
