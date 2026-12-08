@echo off
setlocal
set "REPO_DIR=%~dp0"
if "%REPO_DIR:~-1%"=="\" set "REPO_DIR=%REPO_DIR:~0,-1%"

for /f "delims=" %%I in ('python -c "import sys, sysconfig; print(sys.executable); print(sysconfig.get_path('scripts'))"') do (
    if not defined PY_EXE (
        set "PY_EXE=%%I"
    ) else (
        set "SCRIPTS_DIR=%%I"
    )
)

if not defined PY_EXE (
    echo Error: Python was not found in PATH.
    pause
    exit /b 1
)

if not exist "%SCRIPTS_DIR%" mkdir "%SCRIPTS_DIR%"
set "CMD_PATH=%SCRIPTS_DIR%\rgb.cmd"

(
    echo @echo off
    echo "%PY_EXE%" "%REPO_DIR%\keyboard_sync.py" --fps 40 --smoothing 0.15 --threshold 1 %%*
) > "%CMD_PATH%"

echo Installed global command: %CMD_PATH%
echo You can now open any terminal and type: rgb
pause
