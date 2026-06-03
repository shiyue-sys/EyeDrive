@echo off
setlocal

rem ============================================================
rem  EyeDrive installer build script
rem
rem  This script compiles installer.iss with Inno Setup.
rem  Run build.bat first so dist\EyeDrive\EyeDrive.exe exists.
rem ============================================================

cd /d "%~dp0"

echo.
echo ============================================================
echo  EyeDrive installer build tool
echo ============================================================
echo.

if not exist "dist\EyeDrive\EyeDrive.exe" (
    echo [ERROR] dist\EyeDrive\EyeDrive.exe was not found.
    echo Run build.bat first, then run build_installer.bat.
    echo.
    pause
    exit /b 1
)

if not exist "dist\EyeDrive\_internal" (
    echo [ERROR] dist\EyeDrive\_internal was not found.
    echo Run build.bat again and make sure the PyInstaller build succeeds.
    echo.
    pause
    exit /b 1
)

if not exist "dist\EyeDrive\config.json" (
    echo [ERROR] dist\EyeDrive\config.json was not found.
    echo The installer needs this default config file.
    echo.
    pause
    exit /b 1
)

if not exist "installer.iss" (
    echo [ERROR] installer.iss was not found.
    echo.
    pause
    exit /b 1
)

set "ISCC="
for /f "delims=" %%I in ('where iscc 2^>nul') do (
    if not defined ISCC set "ISCC=%%I"
)

if not defined ISCC (
    if exist "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" set "ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
)

if not defined ISCC (
    if exist "%ProgramFiles%\Inno Setup 6\ISCC.exe" set "ISCC=%ProgramFiles%\Inno Setup 6\ISCC.exe"
)

if not defined ISCC (
    if exist "%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe" set "ISCC=%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe"
)

if not defined ISCC (
    echo [ERROR] Inno Setup 6 was not found.
    echo.
    echo Install it from:
    echo     https://jrsoftware.org/isdl.php
    echo.
    echo Or install with winget:
    echo     winget install --id JRSoftware.InnoSetup -e
    echo.
    echo After installing, run build_installer.bat again.
    echo.
    pause
    exit /b 1
)

echo [1/2] Using Inno Setup compiler:
echo     %ISCC%
echo.

if exist "installer" rmdir /s /q "installer"
mkdir "installer"

echo [2/2] Building installer. This may take a long time...
echo.
"%ISCC%" "installer.iss"

if errorlevel 1 (
    echo.
    echo [ERROR] Installer build failed. Please read the error output above.
    echo.
    pause
    exit /b 1
)

echo.
echo Installer build completed.
echo.
echo Output folder:
echo     %cd%\installer\
echo.
echo Important:
echo     If .bin files are generated beside EyeDrive_Setup.exe,
echo     send EyeDrive_Setup.exe and all .bin files together.
echo.
dir /b "installer"
echo.
pause
