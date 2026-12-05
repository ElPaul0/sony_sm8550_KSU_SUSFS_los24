# Sony sm8550 — LineageOS 24 + SukiSU Nova + SUSFS

Custom kernel build for **Sony Xperia 1 V (`pdx234`)** (5 V / `pdx237` defconfig kept for later).

Private fork of [Kingo64/sony_sm8550_KSU_SUSFS](https://github.com/Kingo64/sony_sm8550_KSU_SUSFS), itself based on [planktonzp](https://github.com/planktonzp/a16_sony_sm8550_SukiSU_SUSFS) / [spacealtctrl](https://github.com/spacealtctrl/a16_sony_sm8550_SukiSU_SUSFS).

## Goal

Match the **stock LineageOS 24 boot** as closely as possible, while integrating current **SukiSU Nova** + **SUSFS**, to keep Play Integrity / RCS stable and recover deep mount hiding that Magisk cannot match.

## Target

| Item | Value |
|------|--------|
| Device | Xperia 1 V — `pdx234` / XQ-DQ54 |
| ROM | LineageOS **24.0** (tested against nightly **20261122**) |
| Kernel tree | [`LineageOS/android_kernel_sony_sm8550`](https://github.com/LineageOS/android_kernel_sony_sm8550) `@ lineage-24.0` |
| Defconfig | Extracted from stock `boot.img` (LOS 20261122) |
| Root | **SukiSU Nova** (`builtin` hooks) |
| Hide | **SUSFS** — `simonpunk/susfs4ksu` branch `gki-android13-5.15` |

## Features (build pipeline)

- SukiSU Nova (replaces SukiSU Ultra)
- SUSFS (filesystem / mount view hiding)
- Baseband-guard LSM
- Optional ZRAM LZ4KD optimizations
- AnyKernel3 flashable zip + `Image`

## Build (GitHub Actions)

1. Repo → **Actions** → workflow **Release** → **Run workflow**
2. Suggested inputs:
   - KernelSU Variant: `SukiSU`
   - Enable SUSFS: `true`
   - Enable ZRAM: `true`
   - Release Version: e.g. `v0.1.0-los24-r1`
3. Artifacts / release assets: `AnyKernel3-pdx234-*.zip`, `Image-pdx234`, `build-info-pdx234.txt`

Local builds are preferred for iteration (ccache + reused clang); Actions is fine for smoke tests.

## Install (once a build exists)

1. Run **LineageOS 24.0** matching the build base (or same kernel tree era)
2. Download `AnyKernel3-pdx234-*.zip` from Releases / Artifacts
3. Flash via recovery **or** fastbootd (preferred if Windows bootloader USB drivers are flaky)
4. Install **[SukiSU Nova](https://github.com/SukiSU-Nova/SukiSU-Nova)** manager APK
5. Reboot → install `susfs4ksu` module if needed → configure hide scope

Keep a **stock `boot.img`** from your LOS nightly for rollback.

## Status

Work in progress. First LOS 24 + Nova rebase; expect iteration on SusFS fixups / boot stability.

## Credits

- [Kingo64](https://github.com/Kingo64/sony_sm8550_KSU_SUSFS) — workflow & Sony SusFS fixups
- [planktonzp](https://github.com/planktonzp/a16_sony_sm8550_SukiSU_SUSFS) / [spacealtctrl](https://github.com/spacealtctrl/a16_sony_sm8550_SukiSU_SUSFS) — original sm8550 SukiSU+SUSFS line
- [SukiSU-Nova](https://github.com/SukiSU-Nova/SukiSU-Nova) / ShirkNeko — root solution
- [simonpunk](https://gitlab.com/simonpunk/susfs4ksu) — SUSFS
- [sidex15](https://github.com/sidex15/ksu_module_susfs) — SUSFS userspace module
- [vc-teahouse](https://github.com/vc-teahouse/Baseband-guard) — Baseband-guard
- LineageOS & Sony Open Devices — kernel / device trees
- [tiann](https://github.com/tiann/KernelSU) — original KernelSU

## License

Linux kernel modifications: **GPLv2**. Use at your own risk; always keep a stock boot backup.
