#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
安装包批量安装工具 - 单文件版本
完全离线使用，无需安装Python环境
支持Windows、Linux、macOS
自动检测SSD/HDD并选择最优安装策略

使用方法：
1. Windows: 双击 InstallerTool.exe
2. Linux: ./InstallerTool
3. macOS: ./InstallerTool
"""

import sys
import os

def check_dependencies():
    """检查运行时依赖"""
    missing = []

    # 检查tkinter
    try:
        import tkinter
    except ImportError:
        missing.append("tkinter")

    # 检查必要的系统命令
    if sys.platform == 'win32':
        pass  # Windows命令检查
    elif sys.platform == 'darwin':
        pass  # macOS命令检查
    else:
        pass  # Linux命令检查

    if missing:
        print(f"缺少依赖: {', '.join(missing)}")
        print("请安装缺失的依赖后重试")
        return False

    return True

if __name__ == '__main__':
    if check_dependencies():
        # 导入并运行主程序
        from installer_gui import main
        main()
