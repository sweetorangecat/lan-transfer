# -*- coding: utf-8 -*-
"""
局域网文件与文本传输 - 主程序入口（默认启动 GUI）
打包后子进程用 --server 仅跑服务，避免再开一个客户端窗口
"""
import os
import sys

# 打包后从 Finder 双击启动时无控制台，先忽略 SIGPIPE，再重定向 stdout/stderr，避免进程被系统杀掉
if getattr(sys, "frozen", False):
    try:
        import signal
        signal.signal(signal.SIGPIPE, signal.SIG_IGN)
    except Exception:
        pass
    try:
        is_tty = getattr(sys.stdout, "isatty", None)
        if not (is_tty and is_tty()):
            sys.stdout = open(os.devnull, "w", encoding="utf-8")
            sys.stderr = open(os.devnull, "w", encoding="utf-8")
    except Exception:
        try:
            sys.stdout = open(os.devnull, "w", encoding="utf-8")
            sys.stderr = open(os.devnull, "w", encoding="utf-8")
        except Exception:
            pass

# 子进程模式：仅当明确传入 --server 时只跑服务、不打开 GUI（保证只有一个客户端）
# 必须严格匹配，避免 macOS 等系统传入 -psn_0_xxx 等导致误判
_is_server = (
    len(sys.argv) >= 2
    and sys.argv[1] == "--server"
    and not (sys.argv[1].startswith("-") and "psn_" in sys.argv[1])
)
if _is_server:
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 5000
    # 子进程也需切到资源目录，否则打包后读 templates 等可能失败
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        try:
            os.chdir(sys._MEIPASS)
        except Exception:
            pass
    from server import run_server
    run_server(host="0.0.0.0", port=port)
    sys.exit(0)

# 打包后从 Finder 启动时 cwd 可能不是资源目录，尽早切到 _MEIPASS（失败不阻塞启动）
if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
    try:
        os.chdir(sys._MEIPASS)
    except Exception:
        pass


def _show_startup_error(msg):
    """打包后从 Finder 启动失败时弹窗，无 GUI 时写日志"""
    try:
        import tkinter as tk
        from tkinter import messagebox
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("启动失败", msg)
        root.destroy()
    except Exception:
        pass


if __name__ == "__main__":
    try:
        import qrcode  # noqa: F401
        from gui import main
        main()
    except Exception as e:
        import traceback
        err_msg = traceback.format_exc()
        _show_startup_error(str(e))
        if getattr(sys, "frozen", False):
            from pathlib import Path
            if sys.platform == "darwin":
                log_dir = Path.home() / "Library" / "Logs" / "LanTransfer"
            else:
                log_dir = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "LanTransfer"
            log_dir.mkdir(parents=True, exist_ok=True)
            (log_dir / "startup_error.txt").write_text(err_msg, encoding="utf-8")
        sys.exit(1)
