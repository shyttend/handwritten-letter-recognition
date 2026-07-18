#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
手写字母识别系统 - 简化版GUI启动器
不弹出CMD窗口，在后台运行服务器和客户端
"""

import tkinter as tk
from tkinter import ttk, messagebox
import socket
import subprocess
import threading
import time
import os
import sys
import platform
from pathlib import Path


# ==================== 配置 ====================

class Config:
    """系统配置"""
    SERVER_HOST = '127.0.0.1'
    SERVER_PORT = 8888
    BASE_DIR = Path(__file__).parent.absolute()
    SERVER_FILE = BASE_DIR / 'serve.py'
    CLIENT_FILE = BASE_DIR / 'client.py'

    # 颜色
    COLORS = {
        'bg': '#f0f0f0',
        'success': '#2ecc71',
        'danger': '#e74c3c',
        'warning': '#f39c12',
        'info': '#3498db'
    }


# ==================== 进程管理器 ====================

class ProcessManager:
    """管理服务器和客户端进程（不显示窗口）"""

    def __init__(self, log_callback=None):
        self.server_process = None
        self.client_process = None
        self.log = log_callback or print

    def is_port_open(self, host, port):
        """检查端口是否开放"""
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        try:
            result = sock.connect_ex((host, port))
            return result == 0
        finally:
            sock.close()

    def start_server(self):
        """启动服务器（不显示窗口）"""
        self.log("正在启动服务器...")

        if not Config.SERVER_FILE.exists():
            self.log(f"错误: 服务器文件不存在")
            return False

        try:
            # 创建进程，不显示窗口
            if platform.system() == 'Windows':
                self.server_process = subprocess.Popen(
                    [sys.executable, str(Config.SERVER_FILE)],
                    creationflags=subprocess.CREATE_NO_WINDOW,  # Windows下不显示窗口
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    stdin=subprocess.PIPE
                )
            else:
                self.server_process = subprocess.Popen(
                    [sys.executable, str(Config.SERVER_FILE)],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    stdin=subprocess.PIPE
                )

            # 等待服务器启动
            for i in range(10):
                if self.is_port_open(Config.SERVER_HOST, Config.SERVER_PORT):
                    self.log("✅ 服务器启动成功")
                    return True
                time.sleep(1)

            self.log("❌ 服务器启动超时")
            return False

        except Exception as e:
            self.log(f"❌ 启动服务器失败: {e}")
            return False

    def start_client(self):
        """启动客户端（不显示窗口）"""
        self.log("正在启动客户端...")

        if not Config.CLIENT_FILE.exists():
            self.log(f"错误: 客户端文件不存在")
            return False

        try:
            if platform.system() == 'Windows':
                self.client_process = subprocess.Popen(
                    [sys.executable, str(Config.CLIENT_FILE)],
                    creationflags=subprocess.CREATE_NO_WINDOW,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    stdin=subprocess.PIPE
                )
            else:
                self.client_process = subprocess.Popen(
                    [sys.executable, str(Config.CLIENT_FILE)],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    stdin=subprocess.PIPE
                )

            self.log("✅ 客户端启动成功")
            return True

        except Exception as e:
            self.log(f"❌ 启动客户端失败: {e}")
            return False

    def stop_server(self):
        """停止服务器"""
        if self.server_process:
            try:
                self.server_process.terminate()
                self.server_process.wait(timeout=3)
                self.log("✅ 服务器已停止")
            except:
                self.server_process.kill()
                self.log("✅ 服务器已强制停止")
            finally:
                self.server_process = None

    def stop_client(self):
        """停止客户端"""
        if self.client_process:
            try:
                self.client_process.terminate()
                self.client_process.wait(timeout=3)
                self.log("✅ 客户端已停止")
            except:
                self.client_process.kill()
                self.log("✅ 客户端已强制停止")
            finally:
                self.client_process = None

    def stop_all(self):
        """停止所有进程"""
        self.stop_server()
        self.stop_client()
        self.log("所有进程已停止")

    def get_status(self):
        """获取状态"""
        server_running = self.server_process and self.server_process.poll() is None
        client_running = self.client_process and self.client_process.poll() is None
        port_open = self.is_port_open(Config.SERVER_HOST, Config.SERVER_PORT)

        return {
            'server': server_running,
            'client': client_running,
            'port': port_open
        }


# ==================== GUI启动器 ====================

class SimpleLauncher:
    """启动器"""

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("手写字母识别系统")
        self.root.geometry("450x350")
        self.root.resizable(False, False)
        self.root.configure(bg='#f0f0f0')

        # 居中显示
        self.center_window()

        # 进程管理器
        self.manager = ProcessManager(self.log)

        # 创建界面
        self.setup_ui()

        # 绑定关闭事件
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

        # 启动状态更新
        self.update_status()

    def center_window(self):
        """窗口居中"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')

    def setup_ui(self):
        """创建界面"""

        # 标题
        title_label = tk.Label(
            self.root,
            text="✍️ 手写字母识别系统",
            font=('Microsoft YaHei', 16, 'bold'),
            bg='#f0f0f0',
            fg='#2c3e50'
        )
        title_label.pack(pady=20)

        # 状态框架
        status_frame = tk.Frame(self.root, bg='#f0f0f0')
        status_frame.pack(pady=10)

        # 服务器状态
        server_frame = tk.Frame(status_frame, bg='#f0f0f0')
        server_frame.pack(pady=5)

        tk.Label(server_frame, text="服务器:", bg='#f0f0f0',
                 font=('Microsoft YaHei', 11)).pack(side='left', padx=10)

        self.server_status = tk.Label(
            server_frame,
            text="● 未运行",
            fg='#e74c3c',
            bg='#f0f0f0',
            font=('Microsoft YaHei', 11, 'bold')
        )
        self.server_status.pack(side='left')

        # 客户端状态
        client_frame = tk.Frame(status_frame, bg='#f0f0f0')
        client_frame.pack(pady=5)

        tk.Label(client_frame, text="客户端:", bg='#f0f0f0',
                 font=('Microsoft YaHei', 11)).pack(side='left', padx=10)

        self.client_status = tk.Label(
            client_frame,
            text="● 未运行",
            fg='#e74c3c',
            bg='#f0f0f0',
            font=('Microsoft YaHei', 11, 'bold')
        )
        self.client_status.pack(side='left')

        # 按钮框架
        btn_frame = tk.Frame(self.root, bg='#f0f0f0')
        btn_frame.pack(pady=20)

        # 第一行按钮
        row1 = tk.Frame(btn_frame, bg='#f0f0f0')
        row1.pack(pady=5)

        self.start_all_btn = tk.Button(
            row1,
            text="🚀 启动全部",
            command=self.start_all,
            bg='#2ecc71',
            fg='white',
            font=('Microsoft YaHei', 10, 'bold'),
            width=15,
            height=1,
            relief='flat',
            cursor='hand2'
        )
        self.start_all_btn.pack(side='left', padx=5)

        self.stop_all_btn = tk.Button(
            row1,
            text="🛑 停止全部",
            command=self.stop_all,
            bg='#e74c3c',
            fg='white',
            font=('Microsoft YaHei', 10, 'bold'),
            width=15,
            height=1,
            relief='flat',
            state='disabled',
            cursor='hand2'
        )
        self.stop_all_btn.pack(side='left', padx=5)

        # 第二行按钮
        row2 = tk.Frame(btn_frame, bg='#f0f0f0')
        row2.pack(pady=5)

        self.start_server_btn = tk.Button(
            row2,
            text="▶️ 启动服务器",
            command=self.start_server,
            bg='#3498db',
            fg='white',
            font=('Microsoft YaHei', 10, 'bold'),
            width=15,
            height=1,
            relief='flat',
            cursor='hand2'
        )
        self.start_server_btn.pack(side='left', padx=5)

        self.stop_server_btn = tk.Button(
            row2,
            text="⏹️ 停止服务器",
            command=self.stop_server,
            bg='#f39c12',
            fg='white',
            font=('Microsoft YaHei', 10, 'bold'),
            width=15,
            height=1,
            relief='flat',
            state='disabled',
            cursor='hand2'
        )
        self.stop_server_btn.pack(side='left', padx=5)

        # 第三行按钮
        row3 = tk.Frame(btn_frame, bg='#f0f0f0')
        row3.pack(pady=5)

        self.start_client_btn = tk.Button(
            row3,
            text="▶️ 启动客户端",
            command=self.start_client,
            bg='#3498db',
            fg='white',
            font=('Microsoft YaHei', 10, 'bold'),
            width=15,
            height=1,
            relief='flat',
            cursor='hand2'
        )
        self.start_client_btn.pack(side='left', padx=5)

        self.stop_client_btn = tk.Button(
            row3,
            text="⏹️ 停止客户端",
            command=self.stop_client,
            bg='#f39c12',
            fg='white',
            font=('Microsoft YaHei', 10, 'bold'),
            width=15,
            height=1,
            relief='flat',
            state='disabled',
            cursor='hand2'
        )
        self.stop_client_btn.pack(side='left', padx=5)

        # 日志显示
        log_label = tk.Label(
            self.root,
            text="📋 运行日志",
            bg='#f0f0f0',
            font=('Microsoft YaHei', 10, 'bold')
        )
        log_label.pack(anchor='w', padx=20, pady=(10, 5))

        self.log_text = tk.Text(
            self.root,
            height=5,
            width=50,
            font=('Consolas', 9),
            bg='white',
            fg='#2c3e50',
            state='normal'
        )
        self.log_text.pack(padx=20, pady=(0, 10))

        # 滚动条
        scrollbar = tk.Scrollbar(self.log_text)
        scrollbar.pack(side='right', fill='y')
        self.log_text.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.log_text.yview)

        # 初始日志
        self.log("系统启动器已就绪")

    def log(self, message):
        """添加日志"""
        timestamp = time.strftime("%H:%M:%S")
        self.log_text.insert('end', f"[{timestamp}] {message}\n")
        self.log_text.see('end')
        self.root.update()

    def update_status(self):
        """更新状态显示"""
        status = self.manager.get_status()

        # 更新服务器状态
        if status['server']:
            self.server_status.config(text="● 运行中", fg='#2ecc71')
            self.start_server_btn.config(state='disabled')
            self.stop_server_btn.config(state='normal')
        else:
            self.server_status.config(text="● 未运行", fg='#e74c3c')
            self.start_server_btn.config(state='normal')
            self.stop_server_btn.config(state='disabled')

        # 更新客户端状态
        if status['client']:
            self.client_status.config(text="● 运行中", fg='#2ecc71')
            self.start_client_btn.config(state='disabled')
            self.stop_client_btn.config(state='normal')
        else:
            self.client_status.config(text="● 未运行", fg='#e74c3c')
            self.start_client_btn.config(state='normal')
            self.stop_client_btn.config(state='disabled')

        # 更新启动/停止全部按钮
        if status['server'] or status['client']:
            self.start_all_btn.config(state='disabled')
            self.stop_all_btn.config(state='normal')
        else:
            self.start_all_btn.config(state='normal')
            self.stop_all_btn.config(state='disabled')

        self.root.after(1000, self.update_status)

    def start_server(self):
        """启动服务器"""

        def run():
            self.manager.start_server()

        threading.Thread(target=run, daemon=True).start()

    def stop_server(self):
        """停止服务器"""
        self.manager.stop_server()

    def start_client(self):
        """启动客户端"""

        def run():
            # 检查服务器是否运行
            if not self.manager.is_port_open(Config.SERVER_HOST, Config.SERVER_PORT):
                self.log("⚠️ 服务器未运行，正在自动启动服务器...")
                if self.manager.start_server():
                    time.sleep(2)
                    self.manager.start_client()
                else:
                    self.log("❌ 服务器启动失败，无法启动客户端")
            else:
                self.manager.start_client()

        threading.Thread(target=run, daemon=True).start()

    def stop_client(self):
        """停止客户端"""
        self.manager.stop_client()

    def start_all(self):
        """启动全部"""

        def run():
            self.log("正在启动全部端口...")
            if self.manager.start_server():
                time.sleep(2)
                self.manager.start_client()

        threading.Thread(target=run, daemon=True).start()

    def stop_all(self):
        """停止全部"""
        self.manager.stop_all()

    def on_closing(self):
        """关闭窗口"""
        if messagebox.askokcancel("退出", "确定要退出吗？正在运行的程序将被关闭。"):
            self.manager.stop_all()
            self.root.destroy()

    def run(self):
        """运行"""
        self.root.mainloop()


# ==================== 简化版 ====================

def ultra_simple():
    """简化版"""
    root = tk.Tk()
    root.title("手写字母识别")
    root.geometry("300x150")

    label = tk.Label(root, text="手写字母识别系统", font=('Arial', 12, 'bold'))
    label.pack(pady=10)

    status = tk.Label(root, text="状态: 就绪", fg='green')
    status.pack()

    manager = ProcessManager()

    def start():
        status.config(text="状态: 启动中...", fg='orange')
        root.update()

        def run():
            if manager.start_server():
                time.sleep(2)
                manager.start_client()
                status.config(text="状态: 运行中", fg='green')
            else:
                status.config(text="状态: 启动失败", fg='red')

        threading.Thread(target=run, daemon=True).start()

    def stop():
        manager.stop_all()
        status.config(text="状态: 已停止", fg='red')

    btn_frame = tk.Frame(root)
    btn_frame.pack(pady=10)

    tk.Button(btn_frame, text="启动", command=start,
              bg='green', fg='white', width=10).pack(side='left', padx=5)
    tk.Button(btn_frame, text="停止", command=stop,
              bg='red', fg='white', width=10).pack(side='left', padx=5)

    root.mainloop()


# ==================== 主程序 ====================

if __name__ == "__main__":
    # 可以选择使用哪个版本

    # 普通版
     app = SimpleLauncher()
     app.run()

    # 简化版
    # ultra_simple()