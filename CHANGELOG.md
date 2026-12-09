# Changelog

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
