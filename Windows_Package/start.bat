@echo off
REM Windows一键启动脚本
REM 使用方法: 双击 start.bat

chcp 65001 > nul
title 安装包批量安装工具

echo.
echo ======================================
echo   安装包批量安装工具 - 启动器
echo ======================================
echo.

REM 检查Python是否安装
python --version > nul 2>&1
if errorlevel 1 (
    echo ❌ 未找到Python，检查是否有打包好的可执行文件...
    echo.

    if exist "dist\InstallerTool.exe" (
        echo ✅ 找到打包好的可执行文件！
        echo 正在启动...
        start "" "dist\InstallerTool.exe"
        goto :end
    )

    echo.
    echo ❌ 未找到可执行文件，也未找到Python
    echo.
    echo 请选择以下方案之一：
    echo   1. 运行 build.bat 进行打包
    echo   2. 安装 Python 后运行此脚本
    echo.
    pause
    exit /b 1
)

REM 尝试运行源码
echo ✅ 检测到Python环境
echo 正在运行主程序...
echo.
python installer_gui.py

:end
echo.
echo 程序已退出
