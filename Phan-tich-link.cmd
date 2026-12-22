@echo off
setlocal
set "PYTHONUTF8=1"
"%~dp0.venv\Scripts\python.exe" "%~dp0phan_tich_gon.py" --links --open %*
if errorlevel 1 echo Kiem tra loi tung nguon o tren. Neu chua cai, chay SETUP.cmd.
pause
