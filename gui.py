# -*- coding: utf-8 -*-
"""
PC 端桌面程序：启动/关闭服务，展示二维码与可点击服务地址
"""
import json
import os
import platform
import socket
import sys
import subprocess
import webbrowser
from pathlib import Path
from urllib.request import urlopen
from urllib.error import URLError, HTTPError

import qrcode
from PIL import Image, ImageTk


def _get_base_dir():
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent


def _get_upload_folder():
    """打包后：Mac 用应用支持目录，Windows 用 exe 同目录"""
    if getattr(sys, "frozen", False):
        if platform.system() == "Darwin":
            # macOS .app：应用支持目录（与 Windows 不同）
            base = Path.home() / "Library" / "Application Support" / "LanTransfer"
            return base / "uploads"
        # Windows：exe 所在目录下
        app_dir = Path(sys.executable).resolve().parent
        return app_dir / "LanTransfer_uploads"
    return _get_base_dir() / "uploads"


BASE_DIR = _get_base_dir()
UPLOAD_FOLDER = _get_upload_folder()
if not getattr(sys, "frozen", False):
    sys.path.insert(0, str(BASE_DIR))

_server_process = None


def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(0.5)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


def start_server(port=8765):
    global _server_process
    if _server_process is not None and _server_process.poll() is None:
        return True
    # 打包后用 --server 子进程仅跑服务；开发时用 main.py --server，避免再开一个客户端
    if getattr(sys, "frozen", False):
        cmd = [sys.executable, "--server", str(port)]
        # 无控制台时子进程继承的 stdout/stderr 可能关闭，导致 SIGPIPE；重定向避免服务进程退出
        _server_process = subprocess.Popen(
            cmd,
            cwd=str(BASE_DIR),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            stdin=subprocess.DEVNULL,
        )
    else:
        cmd = [sys.executable, str(BASE_DIR / "main.py"), "--server", str(port)]
        _server_process = subprocess.Popen(cmd, cwd=str(BASE_DIR))
    return True


def stop_server():
    global _server_process
    if _server_process is None:
        return
    _server_process.terminate()
    try:
        _server_process.wait(timeout=3)
    except subprocess.TimeoutExpired:
        _server_process.kill()
    _server_process = None


def server_running():
    return _server_process is not None and _server_process.poll() is None


def is_port_in_use(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(("127.0.0.1", port)) == 0


def find_available_port(start=5000, end=None):
    """从 start 到 end 找第一个未被占用的端口，找不到返回 None。end 默认 start+10"""
    if end is None:
        end = start + 10
    for p in range(start, min(end + 1, 65536)):
        if not is_port_in_use(p):
            return p
    return None


def open_upload_folder():
    UPLOAD_FOLDER.mkdir(exist_ok=True)
    path = str(UPLOAD_FOLDER)
    if platform.system() == "Darwin":
        subprocess.run(["open", path])
    elif platform.system() == "Windows":
        os.startfile(path)
    else:
        subprocess.run(["xdg-open", path])


def fetch_text_messages(port=8765):
    """请求本地服务获取已接收的文本列表"""
    try:
        with urlopen(f"http://127.0.0.1:{port}/text/list", timeout=1) as r:
            data = json.loads(r.read().decode())
            if data.get("ok") and "messages" in data:
                return data["messages"]
    except (URLError, HTTPError, OSError, ValueError):
        pass
    return []


def main():
    try:
        import tkinter as tk
        from tkinter import ttk, messagebox
    except ImportError:
        print("需要 Python 带 tkinter 支持")
        return

    # macOS 从 Finder 双击启动时工作目录可能不对，先切到资源目录
    if getattr(sys, "frozen", False) and platform.system() == "Darwin":
        try:
            os.chdir(str(BASE_DIR))
        except Exception:
            pass

    DEFAULT_PORT = 5001
    current_port = DEFAULT_PORT
    root = tk.Tk()
    root.title("局域网文件与文本传输")
    root.geometry("400x420")
    root.minsize(380, 380)
    root.resizable(True, True)

    # macOS 从 Finder 双击时让窗口到前台（终端启动无此问题）
    if platform.system() == "Darwin":
        root.attributes("-topmost", True)
        root.after(200, lambda: root.attributes("-topmost", False))
        root.lift()
        root.focus_force()

    # 应用图标
    icon_path = BASE_DIR / "icon.png"
    if icon_path.exists():
        try:
            icon_img = Image.open(icon_path)
            icon_img = icon_img.resize((64, 64), Image.Resampling.LANCZOS)
            icon_photo = ImageTk.PhotoImage(icon_img)
            root.iconphoto(True, icon_photo)
            root._icon_photo = icon_photo  # 保持引用，防止被回收
        except Exception:
            pass

    # 统一风格
    style = ttk.Style()
    style.configure("TFrame", background="#f5f5f5")
    style.configure("TLabel", background="#f5f5f5", font=("", 10))
    style.configure("Title.TLabel", font=("", 11, "bold"))
    style.configure("Muted.TLabel", foreground="#666")
    root.configure(bg="#f5f5f5")

    status_var = tk.StringVar(value="服务未启动")
    url_var = tk.StringVar(value="")
    port_var = tk.StringVar(value=str(DEFAULT_PORT))
    qr_image = None
    qr_label = None
    poll_after_id = None

    def update_qr_and_url():
        nonlocal qr_image, qr_label
        ip = get_local_ip()
        url = f"http://{ip}:{current_port}"
        url_var.set(url)
        qr = qrcode.QRCode(version=1, box_size=5, border=2)
        qr.add_data(url)
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")
        img = img.resize((160, 160), Image.Resampling.LANCZOS)
        qr_image = ImageTk.PhotoImage(img)
        if qr_label:
            qr_label.config(image=qr_image)
            qr_label.image = qr_image

    def refresh_text_display():
        if not server_running():
            return
        messages = fetch_text_messages(current_port)
        text_widget.config(state=tk.NORMAL)
        text_widget.delete("1.0", tk.END)
        if not messages:
            text_widget.insert(tk.END, "暂无收到的文本，手机/网页发送后会显示在这里。\n")
        else:
            for m in messages:
                text_widget.insert(tk.END, f"[{m.get('id', '')}] ", "id")
                text_widget.insert(tk.END, (m.get("text", "") or "").strip() + "\n\n", "body")
        text_widget.config(state=tk.DISABLED)

    def poll_text_messages():
        nonlocal poll_after_id
        refresh_text_display()
        if server_running():
            poll_after_id = root.after(2000, poll_text_messages)

    def on_start():
        nonlocal qr_label, poll_after_id, current_port
        if server_running():
            messagebox.showinfo("提示", "服务已在运行中")
            return
        try:
            port = int(port_var.get().strip())
            if not (1 <= port <= 65535):
                raise ValueError("端口需在 1–65535 之间")
        except ValueError as e:
            messagebox.showerror("错误", f"端口无效：{e}")
            return
        if is_port_in_use(port):
            port = find_available_port(port)
            if port is None:
                messagebox.showerror("错误", f"端口 {port_var.get()} 及其后 10 个端口均已被占用，请先关闭占用程序或更换端口")
                return
            current_port = port
            messagebox.showinfo("提示", f"端口 {port_var.get()} 已被占用，已自动改用端口 {port}")
        else:
            current_port = port
        start_server(current_port)
        for _ in range(50):
            root.update()
            if is_port_in_use(current_port):
                break
            import time
            time.sleep(0.1)
        if not is_port_in_use(current_port):
            status_var.set("启动失败")
            return
        status_var.set("服务已启动")
        port_var.set(str(current_port))
        port_entry.config(state=tk.DISABLED)
        update_qr_and_url()
        if qr_label is None:
            qr_label = ttk.Label(frame_content, image=qr_image)
            qr_label.pack(pady=6)
            qr_label.image = qr_image
        else:
            qr_label.config(image=qr_image)
            qr_label.image = qr_image
        frame_content.pack(fill=tk.BOTH, expand=True)
        if poll_after_id:
            root.after_cancel(poll_after_id)
        poll_text_messages()

    def on_stop():
        nonlocal poll_after_id, current_port
        if not server_running():
            messagebox.showinfo("提示", "服务未在运行")
            return
        if poll_after_id:
            root.after_cancel(poll_after_id)
            poll_after_id = None
        stop_server()  # 终止进程，端口自动释放
        current_port = DEFAULT_PORT
        status_var.set("服务未启动")
        url_var.set("")
        port_var.set(str(DEFAULT_PORT))
        port_entry.config(state=tk.NORMAL)
        frame_content.pack_forget()
        text_widget.config(state=tk.NORMAL)
        text_widget.delete("1.0", tk.END)
        text_widget.insert(tk.END, "服务未启动，暂无文本。\n")
        text_widget.config(state=tk.DISABLED)
        messagebox.showinfo("提示", "服务已关闭，端口已释放")

    # 顶部：端口 + 按钮区
    top_frame = ttk.Frame(root, padding=(12, 10))
    top_frame.pack(fill=tk.X)
    row1 = ttk.Frame(top_frame)
    row1.pack(fill=tk.X)
    ttk.Label(row1, text="端口：").pack(side=tk.LEFT, padx=(0, 4))
    port_entry = ttk.Entry(row1, textvariable=port_var, width=6)
    port_entry.pack(side=tk.LEFT, padx=(0, 12))
    ttk.Button(row1, text="启动服务", command=on_start).pack(side=tk.LEFT, padx=(0, 6))
    ttk.Button(row1, text="关闭服务", command=on_stop).pack(side=tk.LEFT, padx=(0, 6))
    status_container = ttk.Frame(row1)
    status_container.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(8, 0))
    ttk.Label(status_container, textvariable=status_var, style="Muted.TLabel").pack(anchor=tk.W)
    row2 = ttk.Frame(top_frame)
    row2.pack(fill=tk.X, pady=(6, 0))
    ttk.Button(row2, text="打开上传文件夹", command=open_upload_folder).pack(side=tk.LEFT)

    # 二维码与链接（启动后显示）
    frame_content = ttk.Frame(root, padding=(12, 0))
    update_qr_and_url()
    ttk.Label(frame_content, text="扫码或点击链接访问：", style="Muted.TLabel").pack(anchor=tk.W)
    link_label = ttk.Label(frame_content, textvariable=url_var, foreground="#0066cc", cursor="hand2")
    link_label.pack(pady=2, anchor=tk.W)

    def open_url(_e=None):
        # 本机点击用 127.0.0.1 打开，避免防火墙拦截；二维码仍显示 LAN IP 供手机扫
        port = port_var.get().strip()
        if port and server_running():
            webbrowser.open(f"http://127.0.0.1:{port}")
        elif url_var.get():
            webbrowser.open(url_var.get())

    link_label.bind("<Button-1>", open_url)

    # 文本传输展示区（始终显示）
    text_frame = ttk.Frame(root, padding=(12, 10))
    text_frame.pack(fill=tk.BOTH, expand=True)
    ttk.Label(text_frame, text="收到的文本", style="Title.TLabel").pack(anchor=tk.W)
    text_container = ttk.Frame(text_frame)
    text_container.pack(fill=tk.BOTH, expand=True, pady=(4, 0))
    text_inner = tk.Frame(text_container, bg="white", relief=tk.SOLID, borderwidth=1)
    text_inner.pack(fill=tk.BOTH, expand=True)
    text_widget = tk.Text(
        text_inner,
        height=6,
        wrap=tk.WORD,
        font=("", 10),
        padx=8,
        pady=8,
        state=tk.DISABLED,
        bg="#fafafa",
        relief=tk.FLAT,
        cursor="arrow",
    )
    text_scroll = ttk.Scrollbar(text_inner)
    text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    text_scroll.pack(side=tk.RIGHT, fill=tk.Y)
    text_widget.config(yscrollcommand=text_scroll.set)
    text_scroll.config(command=text_widget.yview)
    text_widget.tag_configure("id", foreground="#666")
    text_widget.tag_configure("body", foreground="#333")
    text_widget.insert(tk.END, "服务未启动，暂无文本。\n")
    text_widget.config(state=tk.DISABLED)

    root.mainloop()


if __name__ == "__main__":
    main()
