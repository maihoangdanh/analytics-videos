@echo off
setlocal
set "PYTHONUTF8=1"
set "PY_EXE=%~dp0.venv\Scripts\python.exe"
if not exist "%PY_EXE%" set "PY_EXE=python"

set "TIKTOK_URL=%~1"
if "%TIKTOK_URL%"=="" (
    set /p "TIKTOK_URL=Nhap link TikTok (Enter de bo qua): "
)

if not "%TIKTOK_URL%"=="" (
    if exist "%~dp0tiktok_tikwm_downloader.py" (
        echo [TikWM] Dang phan tich va tai video...
        "%PY_EXE%" "%~dp0tiktok_tikwm_downloader.py" "%TIKTOK_URL%" -o "%~dp0downloads\video.mp4"
        if errorlevel 1 echo [TikWM] Co loi khi tai video qua TikWM.
    )
)

pause