@echo off
REM Windows部署包 - 一键打包分发
REM 使用方法: 双击 package_for_windows.bat

chcp 65001 > nul
title Windows部署包生成器

echo.
echo ======================================
echo   Windows部署包 - 一键打包
echo ======================================
echo.

REM 创建分发目录
if exist "Windows_Package" (
    echo ⚠️  清理旧目录...
    rmdir /s /q "Windows_Package"
)
mkdir "Windows_Package"

echo 📦 复制文件...

REM 复制必要文件
copy "installer_gui.py" "Windows_Package\" > nul
copy "start.bat" "Windows_Package\" > nul
copy "build.bat" "Windows_Package\" > nul
copy "WINDOWS_README.md" "Windows_Package\" > nul

REM 如果有打包好的exe也复制过去
if exist "dist\InstallerTool.exe" (
    echo 📦 复制打包好的可执行文件...
    copy "dist\InstallerTool.exe" "Windows_Package\" > nul
)

REM 创建使用说明
(
echo # 安装包批量安装工具 - Windows版
echo.
echo ## 使用说明
echo.
echo ### 快速开始
echo.
echo **方案一：直接运行（推荐）**
echo.
echo 如果文件夹中有 `InstallerTool.exe`：
echo - 双击 `InstallerTool.exe` 即可运行
echo.
echo **方案二：使用启动脚本**
echo.
echo - 双击 `start.bat` 会自动检测并运行
echo.
echo **方案三：自己打包**
echo.
echo - 双击 `build.bat` 会自动打包成 .exe
echo.
echo **方案四：用Python运行**
echo.
echo - 运行 `python installer_gui.py`
echo.
echo ## 文件说明
echo.
echo | 文件 ^| 说明 ^|
echo ^|------^|------^|
echo ^| InstallerTool.exe ^| 打包好的Windows可执行文件 ^|
echo ^| start.bat ^| 一键启动脚本 ^|
echo ^| build.bat ^| 打包脚本 ^|
echo ^| installer_gui.py ^| 主程序源码 ^|
echo.
echo ## 详细文档
echo.
echo 请查看 `WINDOWS_README.md` 获取完整说明
) > "Windows_Package\使用说明.txt"

echo.
echo ✅ 打包完成！
echo.
echo 📁 分发包位置: Windows_Package\
echo.
echo 📋 包内容:
dir /b Windows_Package\
echo.
echo 💡 下一步:
echo   - 将 Windows_Package 文件夹压缩成zip
echo   - 分发给其他Windows电脑使用
echo.
pause
