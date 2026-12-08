@echo off
setlocal
set "REPO_DIR=%~dp0"
if "%REPO_DIR:~-1%"=="\" set "REPO_DIR=%REPO_DIR:~0,-1%"

for /f "delims=" %%I in ('python -c "import sys, sysconfig; print(sys.executable); print(sysconfig.get_path('scripts'))" 2^>nul') do (
    if not defined PY_EXE (
        set "PY_EXE=%%I"
    ) else (
        set "SCRIPTS_DIR=%%I"
    )
)

if not defined PY_EXE (
    echo Error: Python was not found.
    echo Install Python from https://www.python.org/downloads/ and check "Add Python to PATH".
    pause
    exit /b 1
)

echo Installing required packages...
"%PY_EXE%" -m pip install -r "%REPO_DIR%\requirements.txt"
if errorlevel 1 (
    echo Failed to install dependencies.
    pause
    exit /b 1
)

if not exist "%SCRIPTS_DIR%" mkdir "%SCRIPTS_DIR%"
set "CMD_PATH=%SCRIPTS_DIR%\rgb.cmd"

(
    echo @echo off
    echo "%PY_EXE%" "%REPO_DIR%\keyboard_sync.py" --fps 40 --smoothing 0.15 --threshold 1 %%*
) > "%CMD_PATH%"

echo.
echo Setup complete!
echo Open Command Prompt anywhere and type: rgb
echo (Or double-click start_keyboard_sync.bat)
pause
