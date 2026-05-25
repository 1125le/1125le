#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
安装包批量安装工具
支持扫描文件夹及子文件夹中的安装包，提供GUI界面选择和批量安装
根据磁盘类型智能选择安装策略：SSD并行安装，HDD串行安装
"""

import os
import sys
import subprocess
import platform
import threading
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from queue import Queue
from tkinter import (
    Tk, Frame, Label, Button, Checkbutton, BooleanVar,
    filedialog, messagebox, scrolledtext, ttk
)


class InstallerGUI:
    # 支持的安装包扩展名
    INSTALLER_EXTENSIONS = {
        'Windows': ['.exe', '.msi', '.bat', '.cmd'],
        'Linux': ['.deb', '.rpm', '.sh', '.AppImage', '.run'],
        'Darwin': ['.dmg', '.pkg', '.app']
    }

    def __init__(self, root):
        self.root = root
        self.root.title("安装包批量安装工具")
        self.root.geometry("900x700")
        self.root.minsize(800, 600)

        self.current_os = platform.system()
        self.scan_path = ""
        self.installers = []
        self.selected_installers = {}
        self.install_vars = {}
        self.disk_type = self.detect_disk_type()
        self.is_ssd = self.disk_type['is_ssd']
        self.max_parallel = 3 if self.is_ssd else 1

        self.setup_ui()
        self.display_disk_info()

    def setup_ui(self):
        # 顶部路径选择区域
        path_frame = Frame(self.root, padx=10, pady=10)
        path_frame.pack(fill='x')

        Label(path_frame, text="扫描路径:").pack(side='left')
        self.path_label = Label(path_frame, text="未选择", fg='gray',
                                wraplength=500, justify='left')
        self.path_label.pack(side='left', padx=10, fill='x', expand=True)

        Button(path_frame, text="浏览...", command=self.browse_folder).pack(side='right')
        Button(path_frame, text="开始扫描", command=self.scan_installers).pack(side='right', padx=5)

        # 操作按钮区域
        btn_frame = Frame(self.root, padx=10, pady=5)
        btn_frame.pack(fill='x')

        Button(btn_frame, text="全选", command=self.select_all).pack(side='left', padx=5)
        Button(btn_frame, text="取消全选", command=self.deselect_all).pack(side='left', padx=5)
        Button(btn_frame, text="反选", command=self.invert_selection).pack(side='left', padx=5)

        self.install_btn = Button(btn_frame, text="开始安装", command=self.start_install,
                                  bg='#4CAF50', fg='white', font=('Arial', 10, 'bold'))
        self.install_btn.pack(side='right', padx=5)

        # 安装包列表区域
        list_frame = Frame(self.root, padx=10, pady=5)
        list_frame.pack(fill='both', expand=True)

        Label(list_frame, text="发现的安装包:", font=('Arial', 10, 'bold')).pack(anchor='w')

        # 创建带滚动条的列表框
        self.canvas = ttk.Canvas(list_frame)
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = Frame(self.canvas)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # 绑定鼠标滚轮
        self.canvas.bind_all("<MouseWheel>", self.on_mousewheel)

        # 日志输出区域
        log_frame = Frame(self.root, padx=10, pady=10)
        log_frame.pack(fill='both', expand=False)

        Label(log_frame, text="安装日志:", font=('Arial', 10, 'bold')).pack(anchor='w')

        self.log_text = scrolledtext.ScrolledText(
            log_frame, height=10, wrap='word', state='disabled'
        )
        self.log_text.pack(fill='both', expand=True)

        # 进度条
        self.progress = ttk.Progressbar(self.root, mode='determinate', length=880)
        self.progress.pack(padx=10, pady=5, fill='x')

        self.status_label = Label(self.root, text="就绪", fg='blue')
        self.status_label.pack(pady=5)

    def display_disk_info(self):
        """在状态栏显示磁盘类型信息"""
        disk_info = self.disk_type
        if disk_info['is_ssd']:
            info_text = f"系统盘: {disk_info['name']} (SSD) - 支持并行安装"
            self.status_label.config(text=info_text, fg='green')
        else:
            info_text = f"系统盘: {disk_info['name']} (HDD) - 串行安装"
            self.status_label.config(text=info_text, fg='orange')

    def detect_disk_type(self):
        """检测系统盘类型（SSD或HDD）"""
        if self.current_os == 'Windows':
            return self.detect_windows_disk_type()
        elif self.current_os == 'Linux':
            return self.detect_linux_disk_type()
        elif self.current_os == 'Darwin':
            return self.detect_mac_disk_type()
        else:
            return {'is_ssd': False, 'name': '未知'}

    def detect_windows_disk_type(self):
        """Windows系统检测磁盘类型"""
        try:
            result = subprocess.run(
                ['powershell', '-Command',
                 'Get-PhysicalDisk | Select-Object FriendlyName,MediaType | ConvertTo-Json'],
                capture_output=True, text=True, timeout=10
            )

            if result.returncode == 0 and result.stdout.strip():
                output = result.stdout.strip()
                if 'SSD' in output:
                    return {'is_ssd': True, 'name': 'SSD'}
                elif 'HDD' in output:
                    return {'is_ssd': False, 'name': 'HDD'}

            result = subprocess.run(
                ['wmic', 'diskdrive', 'get', 'model,mediaType', '/format:csv'],
                capture_output=True, text=True, timeout=10
            )

            if result.returncode == 0:
                output = result.stdout.lower()
                if 'ssd' in output or 'solid' in output:
                    return {'is_ssd': True, 'name': 'SSD'}
                elif 'hdd' in output or 'hard' in output:
                    return {'is_ssd': False, 'name': 'HDD'}

            return {'is_ssd': True, 'name': 'SSD (推测)'}
        except Exception:
            return {'is_ssd': True, 'name': 'SSD (默认)'}

    def detect_linux_disk_type(self):
        """Linux系统检测磁盘类型"""
        try:
            system_disk = self.get_linux_system_disk()
            rotational_path = f'/sys/block/{system_disk}/queue/rotational'

            if os.path.exists(rotational_path):
                with open(rotational_path, 'r') as f:
                    is_rotational = int(f.read().strip())
                    return {
                        'is_ssd': not bool(is_rotational),
                        'name': 'SSD' if not is_rotational else 'HDD'
                    }
            return {'is_ssd': True, 'name': 'SSD (推测)'}
        except Exception:
            return {'is_ssd': True, 'name': 'SSD (默认)'}

    def get_linux_system_disk(self):
        """获取Linux系统盘设备名"""
        try:
            result = subprocess.run(
                ['df', '/'],
                capture_output=True, text=True, timeout=5
            )
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                if len(lines) > 1:
                    device = lines[1].split()[0]
                    if device.startswith('/dev/'):
                        return os.path.basename(device).replace('!', '/')
            return 'sda'
        except Exception:
            return 'sda'

    def detect_mac_disk_type(self):
        """macOS系统检测磁盘类型"""
        try:
            result = subprocess.run(
                ['system_profiler', 'SPDisksDataType'],
                capture_output=True, text=True, timeout=10
            )

            if result.returncode == 0:
                output = result.stdout.lower()
                if 'ssd' in output:
                    return {'is_ssd': True, 'name': 'SSD'}
                elif 'hdd' in output or 'hard' in output:
                    return {'is_ssd': False, 'name': 'HDD'}

            return {'is_ssd': True, 'name': 'SSD (推测)'}
        except Exception:
            return {'is_ssd': True, 'name': 'SSD (默认)'}

    def on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def browse_folder(self):
        folder = filedialog.askdirectory(title="选择要扫描的文件夹")
        if folder:
            self.scan_path = folder
            self.path_label.config(text=folder, fg='black')

    def get_supported_extensions(self):
        """获取当前系统支持的安装包扩展名"""
        return self.INSTALLER_EXTENSIONS.get(self.current_os,
                                             self.INSTALLER_EXTENSIONS['Linux'])

    def scan_installers(self):
        """扫描文件夹中的安装包"""
        if not self.scan_path:
            messagebox.showwarning("警告", "请先选择扫描路径")
            return

        # 清空现有列表
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        self.install_vars.clear()
        self.installers.clear()

        extensions = self.get_supported_extensions()
        self.log(f"开始扫描: {self.scan_path}")
        self.log(f"支持的格式: {', '.join(extensions)}")

        count = 0
        for root_dir, dirs, files in os.walk(self.scan_path):
            for file in files:
                file_lower = file.lower()
                if any(file_lower.endswith(ext.lower()) for ext in extensions):
                    full_path = os.path.join(root_dir, file)
                    rel_path = os.path.relpath(full_path, self.scan_path)
                    self.installers.append({
                        'name': file,
                        'path': full_path,
                        'rel_path': rel_path,
                        'size': self.format_size(os.path.getsize(full_path))
                    })
                    count += 1

        # 按路径排序
        self.installers.sort(key=lambda x: x['rel_path'])

        # 创建复选框
        for idx, installer in enumerate(self.installers):
            var = BooleanVar(value=True)
            self.install_vars[idx] = var

            row = Frame(self.scrollable_frame)
            row.pack(fill='x', pady=2)

            cb = Checkbutton(row, variable=var, text="")
            cb.pack(side='left')

            info_text = f"{installer['rel_path']} ({installer['size']})"
            Label(row, text=info_text, anchor='w').pack(side='left', padx=5)

        self.status_label.config(text=f"共发现 {count} 个安装包")
        self.log(f"扫描完成，发现 {count} 个安装包")

    def format_size(self, size_bytes):
        """格式化文件大小"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024
        return f"{size_bytes:.1f} TB"

    def select_all(self):
        """全选"""
        for var in self.install_vars.values():
            var.set(True)

    def deselect_all(self):
        """取消全选"""
        for var in self.install_vars.values():
            var.set(False)

    def invert_selection(self):
        """反选"""
        for var in self.install_vars.values():
            var.set(not var.get())

    def log(self, message):
        """添加日志"""
        self.log_text.config(state='normal')
        self.log_text.insert('end', f"{message}\n")
        self.log_text.see('end')
        self.log_text.config(state='disabled')

    def start_install(self):
        """开始安装选中的安装包"""
        selected = []
        for idx, var in self.install_vars.items():
            if var.get():
                selected.append(self.installers[idx])

        if not selected:
            messagebox.showwarning("警告", "请至少选择一个安装包")
            return

        strategy = "并行安装" if (self.is_ssd and len(selected) >= 2) else "串行安装"
        install_info = f"确定要安装选中的 {len(selected)} 个安装包吗？\n\n安装策略: {strategy}"
        if self.is_ssd:
            install_info += f" (最多{self.max_parallel}个同时)"

        if not messagebox.askyesno("确认", install_info):
            return

        self.install_btn.config(state='disabled')
        self.progress['maximum'] = len(selected)
        self.progress['value'] = 0

        thread = threading.Thread(target=self.install_packages, args=(selected,))
        thread.daemon = True
        thread.start()

    def install_packages(self, selected):
        """安装软件包"""
        total = len(selected)

        if self.is_ssd and len(selected) >= 2:
            self.install_packages_parallel(selected)
        else:
            self.install_packages_serial(selected)

    def install_packages_serial(self, selected):
        """串行安装（机械硬盘使用）"""
        total = len(selected)

        for idx, installer in enumerate(selected, 1):
            self.root.after(0, lambda i=idx: self.status_label.config(
                text=f"正在安装 ({i}/{total}): {installer['name']}"
            ))
            self.root.after(0, lambda m=f"[{idx}/{total}] 开始安装: {installer['name']}": self.log(m))

            success = self.run_installer(installer)

            if success:
                self.root.after(0, lambda m=f"✓ {installer['name']} 安装成功": self.log(m))
            else:
                self.root.after(0, lambda m=f"✗ {installer['name']} 安装失败": self.log(m))

            self.root.after(0, lambda v=idx: self.progress.config(value=v))

        self.root.after(0, self.install_complete)

    def install_packages_parallel(self, selected):
        """并行安装（固态硬盘使用）"""
        total = len(selected)
        completed = {'count': 0}
        lock = threading.Lock()

        def install_worker(installer):
            """并行安装的工作线程"""
            success = self.run_installer(installer)
            with lock:
                completed['count'] += 1
                self.root.after(0, lambda c=completed['count'], s=success, n=installer['name']:
                              self.update_parallel_progress(c, total, s, n))
            return success

        self.log(f"检测到SSD，开始并行安装（最多{self.max_parallel}个同时）")
        self.root.after(0, lambda: self.status_label.config(
            text=f"SSD模式：并行安装中..."
        ))

        with ThreadPoolExecutor(max_workers=self.max_parallel) as executor:
            futures = {executor.submit(install_worker, installer): installer
                      for installer in selected}

            for future in as_completed(futures):
                installer = futures[future]
                try:
                    future.result()
                except Exception as e:
                    self.root.after(0, lambda n=installer['name'], err=str(e):
                                  self.log(f"✗ {n} 安装异常: {err}"))

        self.root.after(0, self.install_complete)

    def update_parallel_progress(self, completed_count, total, success, name):
        """更新并行安装进度"""
        self.progress['value'] = completed_count
        self.status_label.config(
            text=f"正在安装 ({completed_count}/{total}): {name}"
        )
        if success:
            self.log(f"✓ {name} 安装成功")
        else:
            self.log(f"✗ {name} 安装失败")

    def run_installer(self, installer):
        """执行单个安装包"""
        path = installer['path']
        ext = Path(path).suffix.lower()

        try:
            if self.current_os == 'Windows':
                return self.run_windows_installer(path, ext)
            elif self.current_os == 'Linux':
                return self.run_linux_installer(path, ext)
            elif self.current_os == 'Darwin':
                return self.run_mac_installer(path, ext)
            else:
                self.log(f"不支持的操作系统: {self.current_os}")
                return False
        except Exception as e:
            self.log(f"安装异常: {str(e)}")
            return False

    def run_windows_installer(self, path, ext):
        """Windows安装逻辑"""
        if ext == '.msi':
            cmd = ['msiexec', '/i', path]
        elif ext in ['.bat', '.cmd']:
            cmd = ['cmd', '/c', path]
        else:
            cmd = [path]

        result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        return result.returncode == 0

    def run_linux_installer(self, path, ext):
        """Linux安装逻辑"""
        if ext == '.deb':
            cmd = ['sudo', 'dpkg', '-i', path]
        elif ext == '.rpm':
            cmd = ['sudo', 'rpm', '-i', path]
        elif ext in ['.sh', '.run']:
            os.chmod(path, 0o755)
            cmd = ['bash', path]
        elif ext == '.appimage':
            os.chmod(path, 0o755)
            cmd = [path, '--appimage-extract-and-run']
        else:
            cmd = ['bash', path]

        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        return result.returncode == 0

    def run_mac_installer(self, path, ext):
        """macOS安装逻辑"""
        if ext == '.dmg':
            # 挂载DMG并复制到Applications
            mount_point = '/tmp/installer_mount'
            subprocess.run(['hdiutil', 'attach', path, '-mountpoint', mount_point],
                         capture_output=True)

            # 查找.app并复制
            apps = list(Path(mount_point).glob('*.app'))
            if apps:
                app_dest = Path('/Applications') / apps[0].name
                if app_dest.exists():
                    subprocess.run(['rm', '-rf', str(app_dest)], capture_output=True)
                result = subprocess.run(['cp', '-R', str(apps[0]), '/Applications/'],
                                      capture_output=True)
                subprocess.run(['hdiutil', 'detach', mount_point], capture_output=True)
                return result.returncode == 0
            return False

        elif ext == '.pkg':
            cmd = ['sudo', 'installer', '-pkg', path, '-target', '/']
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            return result.returncode == 0

        return False

    def install_complete(self):
        """安装完成回调"""
        self.install_btn.config(state='normal')
        self.status_label.config(text="安装完成")
        self.log("=" * 50)
        self.log("所有安装任务已完成")
        messagebox.showinfo("完成", "安装任务已完成！")


def main():
    root = Tk()
    app = InstallerGUI(root)
    root.mainloop()


if __name__ == '__main__':
    main()
