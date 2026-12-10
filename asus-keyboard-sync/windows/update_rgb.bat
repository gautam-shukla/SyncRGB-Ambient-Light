@echo off
setlocal
for %%I in ("%~dp0..") do set "APP_DIR=%%~fI"
for %%I in ("%~dp0..\..") do set "ROOT_DIR=%%~fI"

echo Updating SyncRGB to the latest version...
echo.

if exist "%ROOT_DIR%\.git" (
    where git >nul 2>&1
    if not errorlevel 1 (
        pushd "%ROOT_DIR%"
        git fetch origin main
        if errorlevel 1 (
            popd
            echo Failed to fetch updates from GitHub. Check your internet connection.
            pause
            exit /b 1
        )
        git reset --hard origin/main
        popd
        goto :reinstall
    )
)

set "ZIP_URL=https://github.com/shantoshdurai/SyncRGB-Ambient-Light/archive/refs/heads/main.zip"
set "ZIP_FILE=%TEMP%\syncrgb_main.zip"
set "EXT_DIR=%TEMP%\syncrgb_update"

if exist "%ZIP_FILE%" del /f /q "%ZIP_FILE%" >nul 2>&1
if exist "%EXT_DIR%" rmdir /s /q "%EXT_DIR%" >nul 2>&1

echo Downloading latest release from GitHub...
powershell -NoProfile -ExecutionPolicy Bypass -Command "Invoke-WebRequest -Uri '%ZIP_URL%' -OutFile '%ZIP_FILE%'"
if not exist "%ZIP_FILE%" (
    echo Failed to download update. Check your internet connection.
    pause
    exit /b 1
)

echo Extracting files...
powershell -NoProfile -ExecutionPolicy Bypass -Command "Expand-Archive -Path '%ZIP_FILE%' -DestinationPath '%EXT_DIR%' -Force"
if errorlevel 1 (
    echo Failed to extract update.
    pause
    exit /b 1
)

xcopy "%EXT_DIR%\SyncRGB-Ambient-Light-main\*" "%ROOT_DIR%\" /E /Y /I /Q >nul
del /f /q "%ZIP_FILE%" >nul 2>&1
rmdir /s /q "%EXT_DIR%" >nul 2>&1

:reinstall
echo.
echo Refreshing packages and 'rgb' command...
call "%~dp0install_rgb.bat"
exit /b %ERRORLEVEL%
