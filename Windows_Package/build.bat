@echo off
chcp 65001 > nul
REM 安装包批量安装工具 - 打包脚本 (Windows)
REM 使用方法: 双击运行 build.bat

echo ======================================
echo 安装包批量安装工具 - 打包程序
echo ======================================
echo.

REM 检测Python是否安装
python --version > nul 2>&1
if errorlevel 1 (
    echo ❌ 错误: 未找到 Python
    echo 请先安装 Python 3.6 或更高版本
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

REM 检测PyInstaller是否安装
python -c "import PyInstaller" > nul 2>&1
if errorlevel 1 (
    echo ⚠️  PyInstaller 未安装，正在安装...
    pip install pyinstaller
    if errorlevel 1 (
        echo ❌ PyInstaller 安装失败
        echo 请尝试手动安装: pip install pyinstaller
        pause
        exit /b 1
    )
    echo ✅ PyInstaller 安装完成
    echo.
)

echo 开始打包...
echo.

REM 创建构建目录
if not exist "dist" mkdir dist
if not exist "build" mkdir build

REM PyInstaller 打包命令
python -m PyInstaller ^
    --name="InstallerTool" ^
    --onefile ^
    --windowed ^
    --noconfirm ^
    --clean ^
    installer_gui.py

if errorlevel 1 (
    echo ❌ 打包失败
    pause
    exit /b 1
)

echo.
echo ======================================
echo ✅ 打包完成！
echo ======================================
echo.
echo 可执行文件位置: dist\InstallerTool.exe
echo.
echo 使用方法:
echo   1. 将 dist\InstallerTool.exe 复制到目标电脑
echo   2. 直接双击运行，无需安装Python环境
echo.
pause
