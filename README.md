# LineageOS 24 Custom Kernel — Sony Xperia 1 V / 5 V (sm8550)
<img src="./assets/sonysuki.png" alt="Sony sm8550 KSU" width="100" height="150"/>

## Branches
| Branch | Root | Status |
| --- | --- | --- |
| **`main`** | **SukiSU Nova** (pin `4bec532`) + SUSFS | Known-good — release **`v2.0.3-ksu-susfs`** |
| **`kaze`** | **KazeSU** `v1.0.1` + SUSFS | Active experiment (this branch) |

Default GitHub branch stays **`main`** until a Kaze build is validated on device.

## Requirements
- **ROM**: LineageOS 24.0 (Android 17 / API 37)
- **Device**: Sony Xperia 1 V (`pdx234`) / Sony Xperia 5 V (`pdx237` — defconfig ready, not actively tested yet)
- **Recovery**: [TWRP](https://xdaforums.com/t/recovery-unofficial-updated-teamwin-recovery-project-3-7-1-for-xperia-1v-03-20-2024.4662645/) **or** Lineage recovery / **fastbootd**

## Features (`kaze`)
- **KazeSU** `v1.0.1` (GitHub clone — not the zako mirror)
- **SUSFS (ඞ)** — `simonpunk/susfs4ksu` (`gki-android13-5.15`) + Sony namespace fixup
- **Kaze SusFS ABI restore** — `patches/kaze_v1.0.1_susfs_restore.patch` (reboot ioctl), `kaze_v1.0.1_susfs_selinux_export.patch`, `kaze_v1.0.1_susfs_vfs_hooks.patch` (classic VFS hooks simonpunk expects; Kaze is syscall-hook only)
- **KSU versionCode locked** to official Kaze manager (`35056`)
- **Stock LOCALVERSION** (`-gdb39b3851f98`)
- **Clang Full LTO** (stock-like; CI uses large swap)
- **KPM** — forced off
- Optional: **[Baseband-guard](https://github.com/vc-teahouse/Baseband-guard)**, **LZ4KD / ZRAM**

## Features (`main` / Nova)
- **SukiSU Nova** pin `4bec532` + SUSFS v2.4.0
- Version lock **`35000`**, same LOCALVERSION / LTO / KPM-off baseline
- Working release: **`v2.0.3-ksu-susfs`** on **XQ-DQ54 (`pdx234`)** + LOS 24

## Installation
1. Run **LineageOS 24.0** (tested on nightly **20261122**)
2. Download the matching release from [Releases](../../releases) (Nova vs Kaze tag)
3. Keep a **stock `boot.img`** from your LOS nightly for rollback
4. Flash the **AnyKernel3** zip via TWRP / Lineage recovery / **fastbootd**
5. Install the matching manager APK:
   - **`main`**: [SukiSU Nova](https://github.com/SukiSU-Nova/SukiSU-Nova) — versionCode **35000**
   - **`kaze`**: [KazeSU](https://github.com/KazeSU/KazeSU/releases/tag/v1.0.1) — versionCode **35056**
6. Reboot → SusFS userspace is built into Kaze manager/ksud; Nova line still uses [ksu_module_susfs](https://github.com/sidex15/ksu_module_susfs) when needed

⚠️ Prefer recovery / fastbootd for the first flash. [Horizon Kernel Flasher](https://github.com/libxzr/HorizonKernelFlasher) only when you already have working root.

## Build (GitHub Actions)
1. Repo → **Actions** → **Release** → **Run workflow**
2. Choose branch:
   - **`main`** → SukiSU Nova workflow inputs
   - **`kaze`** → KazeSU (no variant picker; SusFS / LTO / ZRAM / BBG toggles)
3. Recommended `kaze` inputs: SusFS **on**, LTO Full **on**, ZRAM/BBG **off**, version e.g. `v1.0.0-kaze-susfs`
4. Artifacts: `AnyKernel3-pdx234-kaze.zip`, `Image-pdx234`, `build-info-pdx234.txt`

```powershell
gh workflow run release.yml --ref kaze `
  -f enable_susfs=true `
  -f enable_zram=false `
  -f enable_bbg=false `
  -f enable_lto_full=true `
  -f release_version=v1.0.0-kaze-susfs
```

## Credits, Acknowledgments & Thanks
Forked / adapted from **[Kingo64/sony_sm8550_KSU_SUSFS](https://github.com/Kingo64/sony_sm8550_KSU_SUSFS)** (LOS 23.2 line).

### Core Contributors
- **[tiann](https://github.com/tiann)** — original KernelSU
- **[KazeSU](https://github.com/KazeSU/KazeSU)** — KazeSU (SukiSU Nova / OriginSU lineage)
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

## Resources
- **KazeSU manager**: [KazeSU/KazeSU](https://github.com/KazeSU/KazeSU)
- **Nova manager**: [SukiSU-Nova](https://github.com/SukiSU-Nova/SukiSU-Nova)
- **SUSFS module**: [ksu_module_susfs](https://github.com/sidex15/ksu_module_susfs)
- **Upstream Sony workflow**: [Kingo64/sony_sm8550_KSU_SUSFS](https://github.com/Kingo64/sony_sm8550_KSU_SUSFS)

## License
This kernel is based on the Linux kernel and inherits its **GPLv2** license. All modifications are also released under GPLv2.

## Disclaimer
This kernel is provided as-is without any warranty. Use at your own risk. Always backup your data and keep a stock `boot.img` before flashing custom kernels.
