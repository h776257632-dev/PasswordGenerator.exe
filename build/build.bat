@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion

echo ╔═══════════════════════════════════════════════════════════╗
echo ║          密码/字典生成器 - Nuitka 编译脚本                ║
echo ╚═══════════════════════════════════════════════════════════╝
echo.

:: 检查 Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到 Python，请先安装 Python 3.8+
    pause
    exit /b 1
)

:: 检查 Nuitka
python -c "import nuitka" >nul 2>&1
if errorlevel 1 (
    echo [提示] 正在安装 Nuitka...
    pip install nuitka -i https://pypi.tuna.tsinghua.edu.cn/simple
)

:: 检查依赖
echo [1/4] 安装依赖...
cd /d "%~dp0\.."
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

:: 创建输出目录
if not exist "dist" mkdir dist

:: 编译
echo.
echo [2/4] 正在编译 (这可能需要几分钟)...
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
    echo [错误] 编译失败!
    pause
    exit /b 1
)

echo.
echo [3/4] 清理临时文件...
if exist "main.build" rmdir /s /q "main.build"
if exist "main.dist" rmdir /s /q "main.dist"
if exist "main.onefile-build" rmdir /s /q "main.onefile-build"

echo.
echo ╔═══════════════════════════════════════════════════════════╗
echo ║                      编译完成!                            ║
echo ║                                                           ║
echo ║  输出文件: dist\PasswordGenerator.exe                     ║
echo ╚═══════════════════════════════════════════════════════════╝
echo.

:: 询问是否运行
set /p run="是否立即运行? (Y/N): "
if /i "!run!"=="Y" (
    start "" "dist\PasswordGenerator.exe"
)

endlocal
