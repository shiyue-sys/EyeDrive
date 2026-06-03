@echo off
setlocal

rem ============================================================
rem  EyeDrive Windows build script
rem
rem  Run this from an activated Python environment:
rem      conda activate python3.8
rem      build.bat
rem
rem  PyInstaller is called through "python -m PyInstaller" so the
rem  active Python environment is used.
rem ============================================================

cd /d "%~dp0"

echo.
echo ============================================================
echo  EyeDrive build tool
echo ============================================================
echo.

echo [0/3] Checking Python and PyInstaller...
python --version
if errorlevel 1 (
    echo.
    echo [ERROR] Python was not found in PATH.
    echo Please activate your project environment first:
    echo     conda activate python3.8
    pause
    exit /b 1
)

python -m PyInstaller --version >nul 2>nul
if errorlevel 1 (
    echo.
    echo [ERROR] PyInstaller is not installed in the active Python environment.
    echo Install it with:
    echo     python -m pip install pyinstaller
    pause
    exit /b 1
)

if not exist "eyedrive.spec" (
    echo.
    echo [ERROR] eyedrive.spec was not found.
    echo Current directory:
    echo     %cd%
    pause
    exit /b 1
)

echo.
echo [1/3] Cleaning old build output...
if exist "build" rmdir /s /q "build"
if exist "dist" rmdir /s /q "dist"

echo.
echo [2/3] Building EyeDrive. This may take several minutes...
echo.
python -m PyInstaller eyedrive.spec --clean --noconfirm

if errorlevel 1 (
    echo.
    echo [ERROR] Build failed. Please read the error output above.
    pause
    exit /b 1
)

echo.
echo [3/3] Build completed.
echo.
echo Output folder:
echo     %cd%\dist\EyeDrive\
echo Main executable:
echo     %cd%\dist\EyeDrive\EyeDrive.exe
echo.
echo Copy the whole dist\EyeDrive folder to another Windows PC to run it.
echo.
pause
