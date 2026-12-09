@echo off
chcp 65001 >nul
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (
    py -3 build_socrates_camera_a17.py
) else (
    python build_socrates_camera_a17.py
)
echo.
pause
