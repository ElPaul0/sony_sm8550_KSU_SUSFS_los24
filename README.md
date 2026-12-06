# LineageOS 24 Custom Kernel - SukiSU Nova for the Sony Xperia 1 V & Sony Xperia 5 V
<img src="./assets/sonysuki.png" alt="SukiSU Nova" width="100" height="150"/>

## Requirements
- **ROM**: LineageOS 24.0 (Android 17 / API 37)
- **Device**: Sony Xperia 1 V (`pdx234`) / Sony Xperia 5 V (`pdx237` — defconfig ready, not actively tested yet)
- **Recovery**: [TWRP](https://xdaforums.com/t/recovery-unofficial-updated-teamwin-recovery-project-3-7-1-for-xperia-1v-03-20-2024.4662645/) **or** Lineage recovery / **fastbootd**

## Features
- **SukiSU Nova** (builtin hooks, pinned known-good commit)
- **SUSFS (ඞ) v2.4.0** — `simonpunk/susfs4ksu` (`gki-android13-5.15`)
- **KSU versionCode locked** to official Nova manager (`35000`)
- **Stock LOCALVERSION** alignment (`-gdb39b3851f98`)
- **Clang Full LTO** (stock-like)
- **KPM** — disabled by default (safer boot)
- Optional: **[Baseband-guard](https://github.com/vc-teahouse/Baseband-guard)**
- Optional: **LZ4KD / ZRAM** optimizations
- Optional: **LZ4 1.10.0** upgrade

## Installation
1. Ensure you're running **LineageOS 24.0** (tested on nightly **20261122**)
2. Download the latest release from [Releases](../../releases)
3. Keep a **stock `boot.img`** from your LOS nightly for rollback
4. Flash the **AnyKernel3** zip via:
   - Custom recovery ([TWRP](https://xdaforums.com/t/recovery-unofficial-updated-teamwin-recovery-project-3-7-1-for-xperia-1v-03-20-2024.4662645/)), **or**
   - **fastbootd** (`adb reboot fastboot` → `fastboot flash boot_X boot.img` after packing Image into stock boot)
5. Install the **[SukiSU Nova](https://github.com/SukiSU-Nova/SukiSU-Nova)** manager APK (match versionCode **35000**)
6. Reboot → install **[ksu_module_susfs](https://github.com/sidex15/ksu_module_susfs)** if you use SUSFS userspace features

⚠️ **Warning**: Use [Horizon Kernel Flasher](https://github.com/libxzr/HorizonKernelFlasher) only when flashing on the fly (needs working root). Prefer recovery / fastbootd for the first flash.

📃 **Note**: SUSFS “SUS SU Mode 2” may show as disabled / incompatible — expected when that kernel option is not built in.

## Current working release
- **`v2.0.3-ksu-susfs`** — SukiSU Nova + SUSFS v2.4.0, LTO full, KPM off, version lock `35000`  
  Tested bootable on **XQ-DQ54 (`pdx234`)** with LineageOS 24.

## Build (GitHub Actions)
1. Repo → **Actions** → workflow **Release** → **Run workflow**
2. Useful inputs:
   - KernelSU Variant: `SukiSU`
   - Enable SUSFS: `true` / `false`
   - Enable LTO Full: `true` (recommended)
   - Enable ZRAM / BBG: optional
   - Release Version: e.g. `v2.0.4-…`
3. Artifacts: `AnyKernel3-pdx234-*.zip`, `Image-pdx234`, `build-info-pdx234.txt`

## Build Options
- **SUSFS** — filesystem / mount view hiding
- **LTO Full** — Clang full LTO (heavier CI RAM, closer to stock)
- **ZRAM** — LZ4KD-style optimizations
- **BBG** — Baseband-guard LSM
- **KPM** — forced off in the known-good path (enable only if you know you need it)

## Credits, Acknowledgments & Thanks
Forked / adapted from **[Kingo64/sony_sm8550_KSU_SUSFS](https://github.com/Kingo64/sony_sm8550_KSU_SUSFS)** (LOS 23.2 line), itself based on the spacealtctrl / planktonzp sm8550 SukiSU+SUSFS work.

This wouldn't be possible without:

### Core Contributors
- **[tiann](https://github.com/tiann)** — original KernelSU
- **[SukiSU-Nova](https://github.com/SukiSU-Nova/SukiSU-Nova) / [ShirkNeko](https://github.com/ShirkNeko)** — SukiSU / Nova
- **[simonpunk](https://gitlab.com/simonpunk)** — SUSFS
- **[sidex15](https://github.com/sidex15)** — SUSFS userspace module
- **[Kingo64](https://github.com/Kingo64)** — Sony sm8550 workflow & SusFS fixups
- **[vc-teahouse](https://github.com/vc-teahouse)** — Baseband-guard
- **[zzh20188](https://github.com/zzh20188)** — LZ4 / GKI patch references
- **[WildKernels](https://github.com/WildKernels/AnyKernel3)** — AnyKernel3 branch

### Special Thanks
- **LineageOS Team** — `lineage-24.0` kernel (`android_kernel_sony_sm8550`)
- **Sony Open Devices Project** — device support
- **[libxzr](https://github.com/libxzr)** — Horizon Kernel Flasher
- **[osm0sis](https://github.com/osm0sis)** — original AnyKernel3
- **spacealtctrl / planktonzp** — earlier sm8550 SukiSU+SUSFS line

### Community
- Testers and users who report boots / hide regressions
- KernelSU / SukiSU / SUSFS communities

## Resources
- **Manager**: [SukiSU Nova](https://github.com/SukiSU-Nova/SukiSU-Nova)
- **SUSFS module**: [ksu_module_susfs](https://github.com/sidex15/ksu_module_susfs)
- **Upstream Sony workflow**: [Kingo64/sony_sm8550_KSU_SUSFS](https://github.com/Kingo64/sony_sm8550_KSU_SUSFS)
- **Support**: open an issue in this repository (or discuss on XDA / Reddit)

## License
This kernel is based on the Linux kernel and inherits its **GPLv2** license. All modifications are also released under GPLv2.

## Disclaimer
This kernel is provided as-is without any warranty. Use at your own risk. Always backup your data and keep a stock `boot.img` before flashing custom kernels.
