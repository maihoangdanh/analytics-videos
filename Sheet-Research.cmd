@echo off
setlocal
set "PYTHONUTF8=1"
set "PY_EXE=%~dp0.venv\Scripts\python.exe"
if not exist "%PY_EXE%" set "PY_EXE=python"

if "%~1"=="" (
    echo Cach dung:
    echo   Sheet-Research.cmd prepare ^<ID_HOAC_URL^>
    echo   Sheet-Research.cmd status
    echo   Sheet-Research.cmd cleanup ^<ID_HOAC_HASH^> [--keep-json] [--yes]
    echo   Sheet-Research.cmd cleanup --all-done [--keep-json] [--yes]
    exit /b 1
)

"%PY_EXE%" "%~dp0sheet_research.py" %*
