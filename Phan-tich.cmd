@echo off
setlocal
set "PYTHONUTF8=1"
"%~dp0.venv\Scripts\python.exe" "%~dp0phan_tich.py" %*
if errorlevel 1 echo Khong the hoan tat. Xem loi o tren.
pause
