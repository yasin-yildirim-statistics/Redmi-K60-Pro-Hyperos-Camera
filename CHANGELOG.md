# Changelog

## v1.5.2
- Fixed `libmiai_deblur.so` camera HAL crash on LineageOS Dec 2026+ builds.
- **Full**: Bundled `deblur_txt_dsp.dlc` and `deblur_txt_gpu.dlc` (+2.05 MB) with AI Deblur enabled (`persist.vendor.camera.miaideblur.disable_deblur=0`).
- **Lite & Minimal**: Disabled AI Deblur via `system.prop` (`persist.vendor.camera.miaideblur.disable_deblur=1`) with zero extra size.

## v1.5.1
- Added touchscreen **KernelSU / KernelSU Next / APatch WebUI** (`webroot/index.html`) to switch between **Minimal**, **Lite**, and **Full** builds with one tap and trigger an in-app OTA update immediately.

## v1.5
- Split releases into 3 deflate-9 compressed packages with dedicated OTA update channels:
  - `Minimal` (~120 MB): No LineageOS 518743 dropped blobs, no Motion Tracking Focus models. For ROMs that still ship stock camera blobs.
  - `Lite` (~310 MB): Includes all LineageOS 518743 camera blobs + Motion Tracking Focus crash guard.
  - `Full` (~405 MB): Includes all LineageOS 518743 camera blobs + all 11 Motion Tracking Focus AI models (`af_*.dlc`).
- Compressed `MiuiCamera.apk` inside the module zip (`deflate-9`), saving ~38 MB on download size with identical runtime files.
- Switching between Minimal, Lite, and Full works by flashing directly on top without uninstalling first.

## v1.4.2
- Added a safety guard in `customize.sh` and `post-fs-data.sh` that resets Motion Tracking Focus (`pref_camera_track_focus_key_capture`) when `af_*.dlc` models are not present, preventing the `libAF.so` / `libSNPE.so` 3-second camera crash loop.

## v1.4.1
- **Root Manager Action Button (`action.sh`):** Tapping the **Action** button in Magisk / KernelSU Next / APatch now opens the GitHub repository directly in your browser.
- **OTA Module Updates (`updateJson`):** Full in-app update & changelog support for Magisk / KernelSU Next / APatch.

## v1.4
- **LineageOS 20261212+ (Commit 518743) Fix (`post-fs-data.sh`):** Fixed `vendor.qti.camera.provider-service_64` `std::bad_alloc` crash in `libcamera_scene.so` (which caused HyperOS Camera to close after 3 seconds).
  - LineageOS `init` mounts `/odm/etc/camera` onto `/vendor/etc/camera` before `post-fs-data.sh` runs, so `/vendor/etc/camera` did not see the `/odm/etc/camera` overlay (making `/vendor/etc/camera/model_back.dlc` missing once commit 518743 merged).
  - Updated `post-fs-data.sh` to directly overlay `$STAGE/etc/camera` onto `/vendor/etc/camera` and `$STAGE/lib/rfsa/adsp` onto `/vendor/lib/rfsa/adsp`.

## v1.3
- **Quality & Color (`system.prop`):** Enabled Display P3 wide color gamut (`persist.vendor.camera.p3enable=1`) and EIS (`persist.vendor.camera.eis.enable=1`).
- **CamX ISP Tuning (`/odm/etc/camera/camxoverridesettings.txt` via OverlayFS):**
  - Enabled Multi-Frame Noise Reduction on secondary lens in Portrait/Bokeh mode (`BokehSlaveMfnrEnable=TRUE`).
  - Disabled heavy CamX debug log spam (`enableTxtLogging=0`, `overrideLogLevels=0x01`) for lower CPU/heat and snappier capture.
- **Device Features (`socrates.xml`):** Enabled `support_camera_aohdr`, `support_video_hfr_mode`, `support_hfr_video_pause`, and `support_camera_audio_focus`.

## v1.2
- Removed the Chinese Leica/permissions startup toast from `socrates` `MiuiCamera.apk` (`smali/com/android/camera/ActivityBase$c.smali`, documented in `patches/0001-remove-startup-toast.patch`).

## v1.1
- Future-proofed for [LineageOS Gerrit 518743](https://review.lineageos.org/c/LineageOS/android_device_xiaomi_socrates/+/518743) (`socrates: Drop unused camera blobs`).
- Bundled all 97 dropped camera blobs (`odm/lib64/camera/plugins/*`, `odm/lib64/camera/components/*`, `odm/lib64/*`, `odm/etc/camera/*`, `odm/lib/rfsa/adsp/*`, `vendor/lib64/*`, `vendor/lib/rfsa/adsp/*`) from `socrates` `OS3.0.304.0.WMKCNXM`.
- Extended `post-fs-data.sh` OverlayFS mounts to cover `/odm/etc/camera`, `/odm/lib/rfsa/adsp`, `/odm/lib64`, `/odm/lib64/camera/components`, and `/odm/lib64/camera/plugins`.

## v1.0
- Fixed `/odm` OverlayFS mounting on crDroid / Magisk / APatch by staging `/odm` files to `/dev/.socrates_odm` (`u:object_r:vendor_file:s0`) and mounting in the global mount namespace via `nsenter -t 1 -m`.

## v0.9
- Initial working port for Redmi K60 Pro (`socrates`) on Android 17 AOSP.
- Switched to native `socrates` `OS3.0.304.0.WMKCNXM` `MiuiCamera.apk`, 4 system camera libs (`libgui` offset patched & `libhidltransport.so` removed), and `socrates.xml`.
- Added 16KB page-alignment (`zipalign_apk`) for in-APK native `.so` libraries and APK Signature Scheme v2 signing.
- Added Android 17 `priv_app_36` SEPolicy rules for `IBGService` and `IMiSysImpl`.
- Fixed 40s capture hang / `1440x1080` fallback by bundling missing `/odm` plugins & libs (`com.xiaomi.plugin.deflicker.so`, `com.xiaomi.plugin.supermoon.so`, `libdeflickerNM.so`, `libsupermoon.so`).
