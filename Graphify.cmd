@echo off
setlocal
pushd "%~dp0" || exit /b 1
set "PYTHONUTF8=1"
set "GRAPHIFY_BACKEND=none"
set "GRAPHIFY_QUERY_LOG_DISABLE=1"
set "GRAPHIFY_OUT=graphify-out"
rem Give Graphify a readable fallback for Git's user-wide ignore path.
if not defined XDG_CONFIG_HOME set "XDG_CONFIG_HOME=%CD%\.cache"

if not exist ".venv\Scripts\graphify.exe" (
    >&2 echo Chua co Graphify. Chay SETUP.cmd neu thieu .venv, sau do cai:
    >&2 echo .venv\Scripts\python.exe -m pip install "graphifyy[watch]==0.9.131"
    popd
    exit /b 1
)

if "%~1"=="" (
    ".venv\Scripts\graphify.exe" extract . --code-only && ".venv\Scripts\graphify.exe" cluster-only .
) else (
    ".venv\Scripts\graphify.exe" %*
)
set "graphify_exit=%ERRORLEVEL%"
popd
exit /b %graphify_exit%
