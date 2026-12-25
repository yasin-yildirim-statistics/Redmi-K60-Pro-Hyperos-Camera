#!/usr/bin/env python3
"""
Redmi K60 Pro (socrates) — Android 17 AOSP HyperOS 3 Camera Module Builder
Produces a ready-to-flash Magisk / KernelSU / KernelSU Next / APatch ZIP module.
"""

import datetime
import glob
import hashlib
import io
import os
import struct
import sys
import zipfile

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_ZIP = os.path.join(SCRIPT_DIR, "Socrates_HyperOS_Camera_A17_v1.3.zip")

REQUIRED_LIBS = [
    "libcamera_algoup_jni.xiaomi.so",
    "libcamera_mianode_jni.xiaomi.so",
    "libmicampostproc_client.so",
    "vendor.xiaomi.hardware.campostproc@1.0.so",
]

MODULE_PROP = """id=socrates_hyperos_camera_a17
name=HyperOS 3 Camera for Redmi K60 Pro (socrates) [A17]
version=v1.5-OS3.0.304
versionCode=150
author=socrates OS3.0.304.0 / A17 port
description=HyperOS 3 MiuiCamera for Redmi K60 Pro on Android 17 AOSP with full Motion Tracking Focus AI models.
updateJson=https://raw.githubusercontent.com/yasin-yildirim-statistics/Redmi-K60-Pro-Hyperos-Camera/main/update.json
"""

SYSTEM_PROP = """# Google Lens
ro.com.google.lens.oem_camera_package=com.android.camera

# Framework allowlists
persist.vendor.camera.privapp.list=com.android.camera,org.lineageos.aperture

# MiuiCamera
ro.miui.notch=1
ro.miui.build.region=global
ro.product.mod_device=socrates_global
ro.miui.ui.version.name=V816
ro.miui.ui.version.code=816

# Quality & Color
persist.vendor.camera.p3enable=1
persist.vendor.camera.eis.enable=1

# Vendor camera identifier
ro.hardware.camera=xiaomi
"""

SEPOLICY_RULE = """# Android 17 MiuiCamera SEPolicy rules (ported from vermeer-miuicamera lineage-24.0)
# Covers platform_app, priv_app, and Android 17 SDK-versioned priv_app_36 domains
allow hal_camera_default platform_app binder { call transfer }
allow platform_app hal_camera_default binder { call transfer }
allow platform_app app_data_file file execute
allow platform_app vendor_hal_camerapostproc_xiaomi_hwservice hwservice_manager find
allow platform_app hal_misys_service service_manager find
allow platform_app default_android_service service_manager find
allow platform_app vendor_camera_prop file { read open getattr map }
allow platform_app vendor_camera_p3enable_prop file { read open getattr map }
allow platform_app vendor_camera_sensor_prop file { read open getattr map }
allow platform_app vendor_audio_prop file { read open getattr map }
allow platform_app qemu_hw_prop file { read open getattr map }
allow platform_app vendor_fp_prop file { read open getattr map }
allow platform_app vendor_display_prop file { read open getattr map }
allow platform_app vendor_panel_info_prop file { read open getattr map }
allow platform_app proc_pressure_mem file { read open getattr }
allow platform_app proc_pressure_cpu file { read open getattr }
allow platform_app proc_pressure_io file { read open getattr }
allow platform_app adsprpcd_file dir { search getattr }

allow hal_camera_default priv_app binder { call transfer }
allow priv_app hal_camera_default binder { call transfer }
allow priv_app app_data_file file execute
allow priv_app vendor_hal_camerapostproc_xiaomi_hwservice hwservice_manager find
allow priv_app hal_misys_service service_manager find
allow priv_app default_android_service service_manager find
allow priv_app vendor_camera_prop file { read open getattr map }
allow priv_app vendor_camera_p3enable_prop file { read open getattr map }
allow priv_app vendor_camera_sensor_prop file { read open getattr map }
allow priv_app vendor_audio_prop file { read open getattr map }
allow priv_app qemu_hw_prop file { read open getattr map }
allow priv_app vendor_fp_prop file { read open getattr map }
allow priv_app vendor_display_prop file { read open getattr map }
allow priv_app vendor_panel_info_prop file { read open getattr map }
allow priv_app proc_pressure_mem file { read open getattr }
allow priv_app proc_pressure_cpu file { read open getattr }
allow priv_app proc_pressure_io file { read open getattr }
allow priv_app adsprpcd_file dir { search getattr }

allow hal_camera_default priv_app_36 binder { call transfer }
allow priv_app_36 hal_camera_default binder { call transfer }
allow priv_app_36 app_data_file file execute
allow priv_app_36 vendor_hal_camerapostproc_xiaomi_hwservice hwservice_manager find
allow priv_app_36 hal_misys_service service_manager find
allow priv_app_36 default_android_service service_manager find
allow priv_app_36 vendor_camera_prop file { read open getattr map }
allow priv_app_36 vendor_camera_p3enable_prop file { read open getattr map }
allow priv_app_36 vendor_camera_sensor_prop file { read open getattr map }
allow priv_app_36 vendor_audio_prop file { read open getattr map }
allow priv_app_36 qemu_hw_prop file { read open getattr map }
allow priv_app_36 vendor_fp_prop file { read open getattr map }
allow priv_app_36 vendor_display_prop file { read open getattr map }
allow priv_app_36 vendor_panel_info_prop file { read open getattr map }
allow priv_app_36 proc_pressure_mem file { read open getattr }
allow priv_app_36 proc_pressure_cpu file { read open getattr }
allow priv_app_36 proc_pressure_io file { read open getattr }
allow priv_app_36 adsprpcd_file dir { search getattr }

allow hal_camera_default default_android_service service_manager find
"""

CUSTOMIZE_SH = r"""#!/system/bin/sh
ui_print "============================================="
ui_print " HyperOS 3 Camera for Redmi K60 Pro (socrates)"
ui_print " Android 17 AOSP Port (v1.0)"
ui_print "============================================="

DEVICE=$(getprop ro.product.device)
ui_print "- Detected device: $DEVICE"
if [ "$DEVICE" != "socrates" ]; then
  ui_print "! Warning: Built for socrates, detected '$DEVICE'. Proceeding anyway..."
fi

ui_print "- Setting permissions and SELinux contexts..."
set_perm_recursive "$MODPATH" 0 0 0755 0644
set_perm_recursive "$MODPATH/system/lib64" 0 0 0755 0644 u:object_r:system_lib_file:s0
if [ -d "$MODPATH/odm_overlay" ]; then
  set_perm_recursive "$MODPATH/odm_overlay" 0 0 0755 0644 u:object_r:vendor_file:s0
fi
set_perm "$MODPATH/post-fs-data.sh" 0 0 0755
set_perm "$MODPATH/action.sh" 0 0 0755

# Guard against Motion Tracking Focus crash loop when af_*.dlc models are absent
CAM_PREFS="/data/data/com.android.camera/shared_prefs/camera_settings_global.xml"
if [ ! -f "/vendor/etc/camera/af_classify.dlc" ] && [ -f "$CAM_PREFS" ]; then
  sed -i '/pref_camera_track_focus_key_capture/s/true/false/g' "$CAM_PREFS" 2>/dev/null || true
fi

ui_print "- Clearing old MiuiCamera package cache if present..."
rm -rf /data/system/package_cache/* 2>/dev/null || true

ui_print "- Done! Reboot to activate HyperOS 3 Camera."
"""

POST_FS_DATA_SH = r"""#!/system/bin/sh
MODDIR=${0%/*}

# Mount missing socrates odm camera blobs (deflicker, supermoon, and LineageOS 518743 dropped blobs) via OverlayFS
# Stage into /dev/.socrates_odm and use nsenter -t 1 -m so Magisk/APatch/KSU all mount in global namespace
if [ -d "$MODDIR/odm_overlay" ]; then
  STAGE="/dev/.socrates_odm"
  rm -rf "$STAGE" 2>/dev/null
  mkdir -p "$STAGE"
  cp -af "$MODDIR/odm_overlay/." "$STAGE/" 2>/dev/null
  find "$STAGE" -type d -exec chmod 0755 {} + 2>/dev/null
  find "$STAGE" -type f -exec chmod 0644 {} + 2>/dev/null
  chcon -R u:object_r:vendor_file:s0 "$STAGE" 2>/dev/null

  MNT_CMD="mount"
  if command -v nsenter >/dev/null 2>&1; then
    MNT_CMD="nsenter -t 1 -m -- mount"
  fi

  for sub in "etc/camera" "lib/rfsa/adsp" "lib64" "lib64/camera/components" "lib64/camera/plugins"; do
    if [ -d "$STAGE/$sub" ] && [ -d "/odm/$sub" ]; then
      $MNT_CMD -t overlay overlay -o "ro,lowerdir=$STAGE/$sub:/odm/$sub" "/odm/$sub" 2>/dev/null || \
        mount -t overlay overlay -o "ro,lowerdir=$STAGE/$sub:/odm/$sub" "/odm/$sub" 2>/dev/null || true
    fi
  done

  # LineageOS init mounts /odm/etc/camera onto /vendor/etc/camera BEFORE post-fs-data runs,
  # so /vendor/etc/camera would still see the un-overlaid /odm/etc/camera (missing model_back.dlc
  # after LineageOS commit 518743) unless we also overlay /vendor/etc/camera and /vendor/lib/rfsa/adsp directly.
  for vsub in "etc/camera" "lib/rfsa/adsp"; do
    if [ -d "$STAGE/$vsub" ] && [ -d "/vendor/$vsub" ]; then
      $MNT_CMD -t overlay overlay -o "ro,lowerdir=$STAGE/$vsub:/vendor/$vsub" "/vendor/$vsub" 2>/dev/null || \
        mount -t overlay overlay -o "ro,lowerdir=$STAGE/$vsub:/vendor/$vsub" "/vendor/$vsub" 2>/dev/null || true
    fi
  done
fi

# Guard against Motion Tracking Focus crash loop when af_*.dlc models are absent
CAM_PREFS="/data/data/com.android.camera/shared_prefs/camera_settings_global.xml"
if [ ! -f "/vendor/etc/camera/af_classify.dlc" ] && [ -f "$CAM_PREFS" ]; then
  sed -i '/pref_camera_track_focus_key_capture/s/true/false/g' "$CAM_PREFS" 2>/dev/null || true
fi

# Ensure Xiaomi vendor/odm camera algorithm libraries have same_process_hal_file context
for dir in /vendor/lib64 /odm/lib64; do
  if [ -d "$dir" ]; then
    for pattern in "libmialgo_*.so" "libmialgoengine.so" "libarcsoft_*.so" "libSNPE.so" "libSnpe*.so" "libsnpe_*.so" "libQnn*.so" "libmiocr.so" "libxmi_*.so" "libal*.so"; do
      for f in "$dir"/$pattern; do
        [ -e "$f" ] && chcon u:object_r:same_process_hal_file:s0 "$f" 2>/dev/null
      done
    done
  fi
done
"""


def find_vendor_source():
    search_dirs = [SCRIPT_DIR, os.path.dirname(SCRIPT_DIR)]
    # 1. Check for proprietary_vendor_xiaomi_vermeer-miuicamera*.zip
    for d in search_dirs:
        matches = sorted(glob.glob(os.path.join(d, "*vermeer-miuicamera*.zip")))
        for m in matches:
            bn = os.path.basename(m).lower()
            if "proprietary_vendor" in bn or "vendor" in bn:
                return ("zip", m)
    # 2. Check for extracted folder
    for d in search_dirs:
        for entry in sorted(os.listdir(d)):
            full = os.path.join(d, entry)
            if os.path.isdir(full) and "vermeer-miuicamera" in entry.lower() and "vendor" in entry.lower():
                return ("dir", full)
    return (None, None)


def extract_vendor_blobs(src_type, src_path):
    apk_parts = {}
    apk_direct = None
    libs = {}

    if src_type == "zip":
        with zipfile.ZipFile(src_path, "r") as zf:
            for name in zf.namelist():
                bn = os.path.basename(name)
                if not bn:
                    continue
                if bn == "MiuiCamera.apk":
                    apk_direct = zf.read(name)
                elif bn.startswith("MiuiCamera.apk.part"):
                    apk_parts[bn] = zf.read(name)
                elif bn in REQUIRED_LIBS:
                    libs[bn] = zf.read(name)
    else:
        for root, _, files in os.walk(src_path):
            for bn in files:
                fp = os.path.join(root, bn)
                if bn == "MiuiCamera.apk":
                    with open(fp, "rb") as f:
                        apk_direct = f.read()
                elif bn.startswith("MiuiCamera.apk.part"):
                    with open(fp, "rb") as f:
                        apk_parts[bn] = f.read()
                elif bn in REQUIRED_LIBS:
                    with open(fp, "rb") as f:
                        libs[bn] = f.read()

    if apk_direct is not None:
        apk_bytes = apk_direct
    elif apk_parts:
        ordered = [apk_parts[k] for k in sorted(apk_parts.keys())]
        apk_bytes = b"".join(ordered)
        print(f"[OK] MiuiCamera.apk reassembled from {len(ordered)} parts ({len(apk_bytes) / (1024*1024):.1f} MB)")
    else:
        raise RuntimeError("MiuiCamera.apk (veya .part00.. parcalari) vendor arsivinde bulunamadi!")

    # Verify APK is a valid ZIP
    try:
        with zipfile.ZipFile(io.BytesIO(apk_bytes), "r") as check_apk:
            if "AndroidManifest.xml" not in check_apk.namelist():
                raise RuntimeError("Birlestirilen MiuiCamera.apk icinde AndroidManifest.xml yok!")
    except zipfile.BadZipFile as e:
        raise RuntimeError(f"Birlestirilen MiuiCamera.apk bozuk: {e}")

    missing = [lib for lib in REQUIRED_LIBS if lib not in libs]
    if missing:
        raise RuntimeError(f"Eksik .so kutuphaneleri: {missing}")

    return apk_bytes, libs


def zipalign_apk(apk_bytes: bytes) -> bytes:
    """Align uncompressed APK entries (16KB for .so native libs, 4B for others) and strip old META-INF sigs."""
    src_buf = io.BytesIO(apk_bytes)
    out_buf = io.BytesIO()
    with zipfile.ZipFile(src_buf, "r") as zin, zipfile.ZipFile(out_buf, "w") as zout:
        for item in zin.infolist():
            if item.filename.startswith("META-INF/") and item.filename.endswith((".RSA", ".EC", ".DSA", ".SF", "MANIFEST.MF")):
                continue
            data = zin.read(item.filename)
            zi = zipfile.ZipInfo(filename=item.filename, date_time=item.date_time)
            zi.compress_type = item.compress_type
            zi.external_attr = item.external_attr
            if item.compress_type == zipfile.ZIP_STORED:
                align = 16384 if item.filename.endswith(".so") else 4
                fn_len = len(item.filename.encode("utf-8"))
                cur_pos = out_buf.tell()
                data_start = cur_pos + 30 + fn_len
                pad = (align - (data_start % align)) % align
                zi.extra = b"\x00" * pad
            zout.writestr(zi, data, compress_type=item.compress_type)
    return out_buf.getvalue()


def is_apk_signed(apk_bytes: bytes) -> bool:
    if b"APK Sig Block 42" in apk_bytes[-1024 * 1024:]:
        return True
    with zipfile.ZipFile(io.BytesIO(apk_bytes), "r") as zf:
        for n in zf.namelist():
            if n.startswith("META-INF/") and n.endswith((".RSA", ".EC", ".DSA")):
                return True
    return False


def sign_apk_v2(apk_bytes: bytes) -> bytes:
    """Sign an unsigned APK with APK Signature Scheme v2 (RSA-2048 + SHA-256)."""
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import padding, rsa
    from cryptography.x509.oid import NameOID

    chunk_size = 1048576
    sig_alg_id = 0x0103  # RSA-PKCS1-v1_5 with SHA-256
    v2_block_id = 0x7109871A

    def lp(data: bytes) -> bytes:
        return struct.pack("<I", len(data)) + data

    def chunk_digests(buf: bytes) -> list[bytes]:
        if not buf:
            return [hashlib.sha256(b"\xa5\x00\x00\x00\x00").digest()]
        out = []
        for off in range(0, len(buf), chunk_size):
            c = buf[off : off + chunk_size]
            out.append(hashlib.sha256(b"\xa5" + struct.pack("<I", len(c)) + c).digest())
        return out

    search_start = max(0, len(apk_bytes) - 65535 - 22)
    eocd_off = apk_bytes.rfind(b"PK\x05\x06", search_start)
    if eocd_off < 0:
        raise RuntimeError("APK imzalanamadi: EOCD bulunamadi")

    cd_size, cd_off = struct.unpack("<II", apk_bytes[eocd_off + 12 : eocd_off + 20])
    if cd_off + cd_size != eocd_off:
        raise RuntimeError("APK imzalanamadi: Central Directory/EOCD yapisi beklenmedik")

    sec_contents = apk_bytes[:cd_off]
    sec_cd = apk_bytes[cd_off:eocd_off]
    sec_eocd = apk_bytes[eocd_off:]

    chunks = chunk_digests(sec_contents) + chunk_digests(sec_cd) + chunk_digests(sec_eocd)
    top = hashlib.sha256()
    top.update(b"\x5a")
    top.update(struct.pack("<I", len(chunks)))
    for d in chunks:
        top.update(d)
    content_digest = top.digest()

    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    subject = issuer = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "Socrates HyperOS Camera Port")])
    now = datetime.datetime.now(datetime.timezone.utc)
    cert = (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(issuer)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - datetime.timedelta(days=1))
        .not_valid_after(now + datetime.timedelta(days=3650 * 3))
        .sign(key, hashes.SHA256())
    )

    cert_der = cert.public_bytes(serialization.Encoding.DER)
    pub_der = key.public_key().public_bytes(
        serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo
    )
    digests_seq = lp(struct.pack("<I", sig_alg_id) + lp(content_digest))
    signed_data = lp(digests_seq) + lp(lp(cert_der)) + lp(b"")
    sig_bytes = key.sign(signed_data, padding.PKCS1v15(), hashes.SHA256())
    sigs_seq = lp(struct.pack("<I", sig_alg_id) + lp(sig_bytes))
    v2_value = lp(lp(lp(signed_data) + lp(sigs_seq) + lp(pub_der)))

    pair = struct.pack("<QI", 4 + len(v2_value), v2_block_id) + v2_value
    rem = (8 + len(pair) + 8 + 16) % 4096
    pad_pair = b""
    if rem != 0:
        need = 4096 - rem
        if need < 12:
            need += 4096
        pad_val = b"\x00" * (need - 12)
        pad_pair = struct.pack("<QI", 4 + len(pad_val), 0x42726577) + pad_val

    pairs = pair + pad_pair
    block_sz = len(pairs) + 8 + 16
    sig_block = struct.pack("<Q", block_sz) + pairs + struct.pack("<Q", block_sz) + b"APK Sig Block 42"

    new_cd_off = cd_off + len(sig_block)
    new_eocd = sec_eocd[:16] + struct.pack("<I", new_cd_off) + sec_eocd[20:]
    return sec_contents + sig_block + sec_cd + new_eocd


def main():
    print("=== Redmi K60 Pro (socrates) Android 17 HyperOS 3 Camera Builder ===")
    src_type, src_path = find_vendor_source()
    if not src_path:
        print("\n[HATA] 'proprietary_vendor_xiaomi_vermeer-miuicamera-lineage-23.2.zip' bulunamadi!")
        print(f"Lutfen bu ZIP dosyasini su klasore kopyalayip tekrar calistirin:\n  {SCRIPT_DIR}")
        sys.exit(1)

    print(f"[OK] Vendor kaynagi bulundu: {src_path}")
    apk_bytes, libs = extract_vendor_blobs(src_type, src_path)

    socrates_apk_path = os.path.join(SCRIPT_DIR, "prebuilt", "socrates_MiuiCamera.apk")
    if os.path.isfile(socrates_apk_path):
        with open(socrates_apk_path, "rb") as af:
            apk_bytes = af.read()
        print(f"[OK] Socrates OS3.0.304.0 MiuiCamera.apk kullaniliyor ({len(apk_bytes)/(1024*1024):.1f} MB)")

    socrates_libs_dir = os.path.join(SCRIPT_DIR, "prebuilt", "socrates_libs")
    if os.path.isdir(socrates_libs_dir):
        for lib_name in REQUIRED_LIBS:
            cand_lib = os.path.join(socrates_libs_dir, lib_name)
            if os.path.isfile(cand_lib):
                with open(cand_lib, "rb") as lf:
                    libs[lib_name] = lf.read()
        print(f"[OK] Socrates OS3.0.304.0 native .so kutuphaneleri kullaniliyor: {socrates_libs_dir}")

    apk_bytes = zipalign_apk(apk_bytes)
    print("[OK] MiuiCamera.apk zipalign yapildi (.so kutuphaneleri 16KB hizalandi).")

    apk_bytes = sign_apk_v2(apk_bytes)
    print("[OK] MiuiCamera.apk APK Signature Scheme v2 ile imzalandi.")

    shim_path = os.path.join(SCRIPT_DIR, "prebuilt", "libgui_shim_miuicamera.so")
    if not os.path.isfile(shim_path):
        raise RuntimeError(f"Shim dosyasi eksik: {shim_path}")

    socrates_xml = None
    for d in [SCRIPT_DIR, os.path.dirname(SCRIPT_DIR)]:
        cand = os.path.join(d, "socrates.xml")
        if os.path.isfile(cand):
            socrates_xml = cand
            print(f"[OK] socrates.xml bulundu ve modula eklenecek: {cand}")
            break

    with zipfile.ZipFile(OUT_ZIP, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as out:
        # Core Magisk / KernelSU files
        out.writestr("module.prop", MODULE_PROP)
        out.writestr("system.prop", SYSTEM_PROP)
        out.writestr("sepolicy.rule", SEPOLICY_RULE)
        out.writestr("customize.sh", CUSTOMIZE_SH)
        out.writestr("post-fs-data.sh", POST_FS_DATA_SH)
        out.writestr(
            "action.sh",
            '#!/system/bin/sh\necho "Opening Redmi K60 Pro HyperOS Camera GitHub repository..."\nam start -a android.intent.action.VIEW -d "https://github.com/yasin-yildirim-statistics/Redmi-K60-Pro-Hyperos-Camera" >/dev/null 2>&1\n',
        )

        # APK (store uncompressed or lightly compressed; ZIP_STORED is safest & fastest for priv-app APKs)
        apk_info = zipfile.ZipInfo("system/priv-app/MiuiCamera/MiuiCamera.apk")
        apk_info.compress_type = zipfile.ZIP_STORED
        out.writestr(apk_info, apk_bytes)

        # Vendor libs + ARM64 shim
        for lib_name, lib_data in libs.items():
            out.writestr(f"system/lib64/{lib_name}", lib_data)
        out.write(shim_path, "system/lib64/libgui_shim_miuicamera.so")

        # Android 17 configs
        cfg_dir = os.path.join(SCRIPT_DIR, "configs")
        out.write(os.path.join(cfg_dir, "privapp-permissions-miuicamera.xml"), "system/etc/permissions/privapp-permissions-miuicamera.xml")
        out.write(os.path.join(cfg_dir, "miuicamera-hiddenapi-package-allowlist.xml"), "system/etc/sysconfig/miuicamera-hiddenapi-package-allowlist.xml")
        out.write(os.path.join(cfg_dir, "public.libraries-xiaomi.txt"), "system/etc/public.libraries-xiaomi.txt")
        out.write(os.path.join(cfg_dir, "public.libraries-miuicamera.txt"), "system/vendor/etc/public.libraries-miuicamera.txt")

        # Optional socrates.xml device_features
        if socrates_xml:
            out.write(socrates_xml, "system/product/etc/device_features/socrates.xml")
            out.write(socrates_xml, "system/vendor/etc/device_features/socrates.xml")

        # Optional missing odm_overlay libs/plugins (deflicker, supermoon) + LineageOS 518743 dropped blobs
        added_arcnames = set()
        odm_lib_dir = os.path.join(SCRIPT_DIR, "prebuilt", "odm_lib64")
        if os.path.isdir(odm_lib_dir):
            for fn in sorted(os.listdir(odm_lib_dir)):
                fp = os.path.join(odm_lib_dir, fn)
                if os.path.isfile(fp):
                    arc = f"odm_overlay/lib64/{fn}"
                    out.write(fp, arc)
                    added_arcnames.add(arc)
        odm_plug_dir = os.path.join(SCRIPT_DIR, "prebuilt", "odm_plugins")
        if os.path.isdir(odm_plug_dir):
            for fn in sorted(os.listdir(odm_plug_dir)):
                fp = os.path.join(odm_plug_dir, fn)
                if os.path.isfile(fp):
                    arc = f"odm_overlay/lib64/camera/plugins/{fn}"
                    out.write(fp, arc)
                    added_arcnames.add(arc)

        odm_etc_cam_dir = os.path.join(SCRIPT_DIR, "prebuilt", "odm_etc_camera")
        if os.path.isdir(odm_etc_cam_dir):
            for fn in sorted(os.listdir(odm_etc_cam_dir)):
                fp = os.path.join(odm_etc_cam_dir, fn)
                if os.path.isfile(fp):
                    arc = f"odm_overlay/etc/camera/{fn}"
                    out.write(fp, arc)
                    added_arcnames.add(arc)

        c518743_dir = os.path.join(SCRIPT_DIR, "prebuilt", "commit_518743")
        if os.path.isdir(c518743_dir):
            c518743_count = 0
            for root_d, _, files in os.walk(c518743_dir):
                for fn in sorted(files):
                    fp = os.path.join(root_d, fn)
                    rel = os.path.relpath(fp, c518743_dir).replace("\\", "/")
                    if rel.startswith("odm/"):
                        arc = "odm_overlay/" + rel[4:]
                    elif rel.startswith("vendor/"):
                        arc = "system/vendor/" + rel[7:]
                    else:
                        continue
                    if arc not in added_arcnames:
                        out.write(fp, arc)
                        added_arcnames.add(arc)
                        c518743_count += 1
            print(f"[OK] LineageOS commit 518743 kamera dosyalari eklendi: {c518743_count} dosya")

    size_mb = os.path.getsize(OUT_ZIP) / (1024 * 1024)
    print(f"\n[BASARILI] Modul olusturuldu: {OUT_ZIP} ({size_mb:.1f} MB)")
    print("Bu ZIP dosyasini Magisk / KernelSU / KernelSU Next / APatch uzerinden kurup telefonu yeniden baslatin.")


if __name__ == "__main__":
    main()
