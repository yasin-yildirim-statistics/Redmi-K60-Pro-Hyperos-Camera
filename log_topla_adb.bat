@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo === Redmi K60 Pro (socrates) HyperOS Camera Hata Log Toplayici ===
echo 1. Telefonu USB Hata Ayiklama acik sekilde bilgisayara baglayin.
echo 2. Once log temizlenecek; sonra telefonda HyperOS Kamerayi acin (ve hata veren modu deneyin).
echo 3. 10-15 saniye sonra bu pencerede Ctrl+C yapin veya bekleyin.
echo.
adb logcat -c
echo Log kaydi basladi! Simdi telefonda kamerayi acin... (15 saniye kaydediliyor)
timeout /t 15 /nobreak >nul
adb logcat -d | findstr /I "MiuiCamera com.android.camera AndroidRuntime CameraService linker libgui_shim libcamera_algoup libcamera_mianode campostproc avc:" > camera_debug_log.txt
echo.
echo [TAMAM] Log kaydedildi: camera_debug_log.txt
echo Bu dosyayi sohbete atarsaniz hatalari tek tek yamayabiliriz.
pause
