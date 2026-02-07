@echo off
setlocal EnableDelayedExpansion

echo ============================================================
echo           Password/Dictionary Generator - Build Script
echo ============================================================
echo.

:: Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found. Please install Python 3.8+
    pause
    exit /b 1
)

:: Check Nuitka
python -c "import nuitka" >nul 2>&1
if errorlevel 1 (
    echo [INFO] Installing Nuitka...
    pip install nuitka -i https://pypi.tuna.tsinghua.edu.cn/simple
)

:: Install dependencies
echo [1/4] Installing dependencies...
cd /d "%~dp0\.."
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

:: Create output directory
if not exist "dist" mkdir dist

:: Compile
echo.
echo [2/4] Compiling (this may take a few minutes)...
echo.

python -m nuitka ^
    --standalone ^
    --onefile ^
    --windows-disable-console ^
    --enable-plugin=tk-inter ^
    --include-package=src ^
    --include-package=customtkinter ^
    --output-dir=dist ^
    --output-filename=PasswordGenerator.exe ^
    --lto=yes ^
    --assume-yes-for-downloads ^
    --remove-output ^
    main.py

if errorlevel 1 (
    echo.
    echo [ERROR] Build failed!
    pause
    exit /b 1
)

echo.
echo [3/4] Cleaning up...
if exist "main.build" rmdir /s /q "main.build"
if exist "main.dist" rmdir /s /q "main.dist"
if exist "main.onefile-build" rmdir /s /q "main.onefile-build"

echo.
echo ============================================================
echo                      Build Complete!
echo.
echo   Output: dist\PasswordGenerator.exe
echo ============================================================
echo.

:: Ask to run
set /p run="Run now? (Y/N): "
if /i "!run!"=="Y" (
    start "" "dist\PasswordGenerator.exe"
)

endlocal
