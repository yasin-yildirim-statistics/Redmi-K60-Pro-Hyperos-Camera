# HyperOS 3 Camera Port for Redmi K60 Pro (`socrates`) — Android 17 AOSP

A self-contained Magisk / KernelSU / KernelSU Next / APatch module that ports the native **HyperOS 3 (`OS3.0.304.0.WMKCNXM`) MiuiCamera** from Redmi K60 Pro (`socrates`) to **Android 17 AOSP** custom ROMs (LineageOS 24, crDroid 17, etc.).

## Features
- Native `socrates` (`OS3.0.304.0.WMKCNXM`) `MiuiCamera.apk`, system JNI/postproc libraries, and `socrates.xml` device features
- Full **MIVI 2.0** rear & front photo processing (`4096x3072` full-res, Night, HDR, Portrait, Pro, 0.6x Ultrawide, 8K Video)
- Fixes missing `/odm` camera plugins/libs (`com.xiaomi.plugin.deflicker.so`, `com.xiaomi.plugin.supermoon.so`, `libdeflickerNM.so`, `libsupermoon.so`) via OverlayFS
- Future-proofed for **LineageOS commit `518743`** (`socrates: Drop unused camera blobs`) — all 97 dropped camera blobs are bundled and mounted via OverlayFS
- Android 17 SEPolicy (`priv_app_36` + `hal_camera_default`) for `IBGService` and `IMiSysImpl`
- Global mount namespace (`nsenter -t 1 -m`) + `/dev/.socrates_odm` staging for full Magisk / KernelSU Next / APatch / crDroid compatibility
- 16KB page-aligned native `.so` libraries inside `MiuiCamera.apk` + APK Signature Scheme v2
- Removed the Chinese Leica/permissions startup toast (`patches/0001-remove-startup-toast.patch`)

## Which build should I download?
1. **`Socrates_HyperOS_Camera_v1.5_Minimal.zip`** (~120 MB) — Smallest package. Does **not** include the camera blobs removed in LineageOS Dec 2026+ or Motion Tracking Focus models. Use this only if your ROM already keeps all stock vendor camera blobs.
2. **`Socrates_HyperOS_Camera_v1.5_Lite.zip`** (~310 MB, recommended) — Includes all LineageOS Dec 2026+ dropped camera blobs for full photo/video support, without the Motion Tracking Focus AI models (includes crash guard).
3. **`Socrates_HyperOS_Camera_v1.5_Full.zip`** (~405 MB) — Everything in Lite plus all 11 Motion Tracking Focus AI models (`af_*.dlc`).

### Switching between Minimal, Lite, and Full
All three builds use the same module ID (`socrates_hyperos_camera_a17`) and each has its own OTA update channel. If **Minimal** crashes on your ROM (or you want to upgrade from **Lite** to **Full**), simply download **Lite** or **Full** and flash it **directly on top** in Magisk, KernelSU Next, or APatch — no need to uninstall first — then reboot.

## Installation
1. Download the build you want from **Releases**.
2. Flash it in Magisk, KernelSU, KernelSU Next, or APatch.
3. Reboot.

## Requirements
- Device: **Redmi K60 Pro (`socrates`)**
- ROM: **Android 17 AOSP** (LineageOS 24, crDroid 17, etc.) with **HyperOS 3 (`OS3.0.304.0`)** compatible vendor/firmware.

## Repository Contents
- `build_socrates_camera_a17.py` — Module builder script (16KB zipalign, APK v2 signer, SEPolicy, `post-fs-data.sh` OverlayFS mount)
- `configs/` — Android 17 priv-app permissions, hiddenapi allowlist, and public library lists
- `socrates.xml` — Device feature flags extracted from `socrates` `OS3.0.304.0.WMKCNXM`
- `patches/` — Smali patches applied to `socrates` `MiuiCamera.apk`
- `log_topla_adb.bat` — Helper script to collect ADB debug logs if needed

## Related Redmi K60 Pro (`socrates`) Projects
- **All Redmi K60 Pro (`socrates`) Mods Hub:** [Ryuketh-Redmi-K60-Pro-Mods](https://github.com/yasin-yildirim-statistics/Ryuketh-Redmi-K60-Pro-Mods)
- **HyperOS Gallery (De-Googled) + MiMediaEditor (A17 Fix) + Camera-Safe MiuiCore:** [Redmi-K60-Pro-HyperOS-Gallery](https://github.com/yasin-yildirim-statistics/Redmi-K60-Pro-HyperOS-Gallery)
- **Google Camera (BSG MGC 9.6) Max Quality Config:** [Redmi-K60-Pro-GCam-Config](https://github.com/yasin-yildirim-statistics/Redmi-K60-Pro-GCam-Config)

> **Note:** Proprietary Xiaomi/ArcSoft binaries (`MiuiCamera.apk`, `.so`, `.dlc`) are not committed to Git due to GitHub's 100 MB file limit and are distributed in **GitHub Releases**. All proprietary camera components belong to Xiaomi / ArcSoft.
