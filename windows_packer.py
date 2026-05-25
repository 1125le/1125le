#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Windows打包助手
在Windows上执行完整的打包流程
"""

import os
import sys
import shutil
import subprocess

def check_python():
    """检查Python是否安装"""
    try:
        result = subprocess.run(
            [sys.executable, '--version'],
            capture_output=True,
            text=True
        )
        return True
    except:
        return False

def install_pyinstaller():
    """安装PyInstaller"""
    print("📦 正在安装 PyInstaller...")
    try:
        subprocess.run(
            [sys.executable, '-m', 'pip', 'install', 'pyinstaller'],
            check=True
        )
        print("✅ PyInstaller 安装成功")
        return True
    except Exception as e:
        print(f"❌ 安装失败: {e}")
        return False

def build_executable():
    """使用PyInstaller打包"""
    print("\n🔨 开始打包...")
    try:
        cmd = [
            sys.executable, '-m', 'PyInstaller',
            '--name', 'InstallerTool',
            '--onefile',
            '--windowed',
            '--noconfirm',
            '--clean',
            'installer_gui.py'
        ]
        result = subprocess.run(cmd, check=True)
        print("✅ 打包完成")
        return True
    except Exception as e:
        print(f"❌ 打包失败: {e}")
        return False

def create_package():
    """创建分发文件夹"""
    print("\n📦 创建分发文件夹...")

    package_dir = "Windows_Package"

    # 清理旧文件夹
    if os.path.exists(package_dir):
        shutil.rmtree(package_dir)

    os.makedirs(package_dir, exist_ok=True)

    # 复制文件
    files_to_copy = [
        'installer_gui.py',
        'start.bat',
        'build.bat',
        'WINDOWS_README.md'
    ]

    for file in files_to_copy:
        if os.path.exists(file):
            shutil.copy2(file, package_dir)
            print(f"✓ {file}")

    # 复制exe文件
    exe_path = os.path.join('dist', 'InstallerTool.exe')
    if os.path.exists(exe_path):
        shutil.copy2(exe_path, package_dir)
        print(f"✓ InstallerTool.exe")

    # 创建README
    readme_path = os.path.join(package_dir, '使用说明.txt')
    with open(readme_path, 'w', encoding='utf-8') as f:
        f.write("""安装包批量安装工具 - Windows版
==================================

快速开始
-------

方案一：直接运行（推荐）
  如果文件夹中有 InstallerTool.exe
  - 双击 InstallerTool.exe 即可运行

方案二：使用启动脚本
  - 双击 start.bat 会自动检测并运行

方案三：自己打包
  - 双击 build.bat 会自动打包成 .exe

方案四：用Python运行
  - 运行 python installer_gui.py

文件说明
-------
  InstallerTool.exe    打包好的Windows可执行文件
  start.bat            一键启动脚本
  build.bat            打包脚本
  installer_gui.py     主程序源码
  WINDOWS_README.md    完整使用文档

详细文档请查看 WINDOWS_README.md
""")

    print(f"\n✅ 分发包已创建: {package_dir}/")
    return package_dir

def main():
    print("=" * 40)
    print("  安装包批量安装工具 - Windows打包助手")
    print("=" * 40)
    print()

    # 检查Python
    if not check_python():
        print("❌ 未找到Python")
        print("请先安装 Python 3.6+")
        input("\n按 Enter 退出...")
        return

    print("✅ Python 已就绪")
    print(f"   版本: {sys.version}")

    # 检查是否需要安装PyInstaller
    try:
        import PyInstaller
        print("✅ PyInstaller 已安装")
    except ImportError:
        if not install_pyinstaller():
            input("\n按 Enter 退出...")
            return

    # 打包
    if build_executable():
        package_dir = create_package()
        print("\n" + "=" * 40)
        print("🎉 打包完成！")
        print("=" * 40)
        print(f"\n📁 分发包位置: {os.path.abspath(package_dir)}")
        print(f"\n📋 下一步:")
        print(f"   1. 将 {package_dir} 文件夹压缩成zip")
        print(f"   2. 发送到你的Windows电脑")
        print(f"   3. 解压后运行 InstallerTool.exe")

    input("\n按 Enter 退出...")

if __name__ == '__main__':
    main()
