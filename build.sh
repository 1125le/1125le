#!/bin/bash
# 安装包批量安装工具 - 打包脚本 (Linux/macOS)
# 使用方法: ./build.sh

set -e

echo "======================================"
echo "安装包批量安装工具 - 打包程序"
echo "======================================"
echo ""

# 检测Python是否安装
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误: 未找到 python3"
    echo "请先安装 Python 3.6 或更高版本"
    exit 1
fi

# 检测PyInstaller是否安装
if ! python3 -c "import PyInstaller" 2> /dev/null; then
    echo "⚠️  PyInstaller 未安装，正在安装..."
    pip3 install pyinstaller
    if [ $? -ne 0 ]; then
        echo "❌ PyInstaller 安装失败"
        echo "请尝试手动安装: pip3 install pyinstaller"
        exit 1
    fi
    echo "✅ PyInstaller 安装完成"
fi

echo ""
echo "开始打包..."
echo ""

# 创建构建目录
mkdir -p dist build

# PyInstaller 打包命令
python3 -m PyInstaller \
    --name="InstallerTool" \
    --onefile \
    --windowed \
    --icon=NONE \
    --add-data="installer_gui.py:." \
    --noconfirm \
    --clean \
    installer_gui.py

echo ""
echo "======================================"
echo "✅ 打包完成！"
echo "======================================"
echo ""
echo "可执行文件位置: dist/InstallerTool"
echo ""
echo "使用方法:"
echo "  1. 将 dist/InstallerTool 复制到目标电脑"
echo "  2. 直接运行，无需安装Python环境"
echo ""
read -p "按 Enter 键退出..."
