@echo off
setlocal
pushd "%~dp0" || exit /b 1
set "PYTHONUTF8=1"
set "PYTHONPATH="
set "PYTHONHOME="
set "PATH=%LOCALAPPDATA%\Microsoft\WinGet\Links;%PATH%"
call :setup
set "result=%errorlevel%"
popd
if not "%result%"=="0" echo Cai dat chua hoan tat. Xem loi o tren va HUONG-DAN.md.
if /i not "%~1"=="--quiet" pause
exit /b %result%

:setup
echo [1/4] Python 3.11 x64
call :findpython
if not errorlevel 1 goto media
where winget.exe >nul 2>&1 || goto missing
winget install --id Python.Python.3.11 -e --scope user --architecture x64 --source winget || exit /b 1
call :findpython || goto missing
:media
echo [2/4] FFmpeg + FFprobe
call :checkmedia
if not errorlevel 1 goto install
where winget.exe >nul 2>&1 || goto missing
winget install --id Gyan.FFmpeg -e --source winget || exit /b 1
call :checkmedia || goto missing
:install
echo [3/4] Moi truong rieng va thu vien
"%BASEPY%" -I setup_windows.py
exit /b %errorlevel%
:findpython
for %%P in ("%LOCALAPPDATA%\Programs\Python\Python311\python.exe" "%ProgramFiles%\Python311\python.exe") do if exist "%%~fP" (
    set "BASEPY=%%~fP"
    exit /b 0
)
for /f "delims=" %%P in ('python.exe -I -c "import sys;assert sys.version_info[:2]==(3,11);print(sys.executable)" 2^>nul') do (
    set "BASEPY=%%P"
    exit /b 0
)
for /f "delims=" %%P in ('py.exe -3.11 -I -c "import sys;print(sys.executable)" 2^>nul') do (
    set "BASEPY=%%P"
    exit /b 0
)
exit /b 1
:checkmedia
ffmpeg.exe -version >nul 2>&1 || exit /b 1
ffprobe.exe -version >nul 2>&1 || exit /b 1
exit /b 0
:missing
echo Can Python 3.11 x64, FFmpeg va FFprobe trong PATH. Cai xong, mo lai SETUP.cmd.
exit /b 1
