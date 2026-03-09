# -*- coding: utf-8 -*-
"""
局域网文件与文本传输 - Flask 后端服务
"""
import os
import socket
import sys
import uuid
from pathlib import Path

from flask import Flask, request, send_from_directory, jsonify, Response


def _get_base_dir():
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent


def _get_upload_folder():
    if getattr(sys, "frozen", False):
        if sys.platform == "darwin":
            base = Path.home() / "Library" / "Application Support" / "LanTransfer"
            return base / "uploads"
        app_dir = Path(sys.executable).resolve().parent
        return app_dir / "LanTransfer_uploads"
    return _get_base_dir() / "uploads"


BASE_DIR = _get_base_dir()
UPLOAD_FOLDER = _get_upload_folder()
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

text_messages = []

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 500 * 1024 * 1024  # 500MB
app.config["UPLOAD_FOLDER"] = str(UPLOAD_FOLDER)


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


@app.route("/test")
def test_page():
    """极简测试页：无文件、无脚本，用于确认是否能显示内容"""
    html = (
        b"<!DOCTYPE html><html><head><meta charset='utf-8'/>"
        b"<style>body{background:#1a1a2e;color:#eee;padding:20px;font-family:sans-serif;}</style></head>"
        b"<body><h1>Test</h1><p>If you see this, the server is OK.</p></body></html>"
    )
    r = Response(html, mimetype="text/html")
    r.headers["Content-Type"] = "text/html; charset=utf-8"
    return r


def _get_templates_dir():
    """返回 templates 目录绝对路径，优先 BASE_DIR"""
    for base in (BASE_DIR, Path(os.getcwd())):
        d = base / "templates"
        if d.is_dir():
            return d
    return BASE_DIR / "templates"


@app.route("/app.js")
def serve_app_js():
    """提供前端脚本"""
    templates_dir = _get_templates_dir()
    js_path = templates_dir / "app.js"
    if not js_path.is_file():
        return Response(b"", status=404)
    with open(js_path, "rb") as f:
        js_bytes = f.read()
    r = Response(js_bytes, mimetype="text/javascript")
    r.headers["Content-Type"] = "text/javascript; charset=utf-8"
    return r


@app.route("/")
def index():
    # 服务端拼接 HTML（不读 index.html），避免文件编码导致只显示背景
    css = "*{box-sizing:border-box}body{font-family:sans-serif;margin:0;padding:16px;background:#1a1a2e;color:#eee;min-height:100vh}h1{font-size:1.4rem;margin:0 0 20px;text-align:center;color:#0f0}.card{background:#16213e;border-radius:12px;padding:16px;margin-bottom:16px}.card h2{font-size:1rem;margin:0 0 12px;color:#7fdbff}input,textarea,button{width:100%;padding:12px;margin:6px 0;border-radius:8px;border:1px solid #333;font-size:16px}input,textarea{background:#0f0f1a;color:#eee}textarea{min-height:100px}button{background:#0f0;color:#000;border:none;font-weight:bold;cursor:pointer}.status{font-size:14px;margin-top:8px;color:#888}.file-list{list-style:none;padding:0;margin:0}.file-list li{display:flex;align-items:center;gap:12px;padding:10px;background:#0f0f1a;border-radius:8px;margin-bottom:6px}.file-list a{color:#7fdbff}.file-thumb{width:48px;height:48px;object-fit:cover;border-radius:6px;flex-shrink:0;background:#0a0a12}.file-default{width:48px;height:48px;border-radius:6px;flex-shrink:0;background:#2a2a4a;display:flex;align-items:center;justify-content:center;color:#666;font-size:20px}.progress-area{display:none}.progress-area.active{display:block}.text-item{background:#0f0f1a;border-radius:8px;padding:12px;margin-bottom:8px}"
    body_parts = [
        "<h1>局域网传输</h1>",
        '<div class="card"><h2>上传文件</h2><input type="file" id="fileInput" multiple /><button id="uploadBtn">上传</button><div class="progress-area" id="progressArea"><div class="progress-bar-wrap"><div class="progress-bar" id="progressBar"></div></div><p class="progress-text" id="progressText"></p></div><p class="status" id="uploadStatus"></p></div>',
        '<div class="card"><h2>发送文本</h2><textarea id="textInput" placeholder="输入要发送的文本..."></textarea><button id="sendTextBtn">发送</button><p class="status" id="textStatus"></p></div>',
        '<div class="card"><h2>已上传文件</h2><button id="refreshFiles">刷新列表</button><ul class="file-list" id="fileList"></ul></div>',
        '<div class="card"><h2>已接收文本</h2><button id="refreshText">刷新列表</button><div class="text-list" id="textList"></div></div>',
    ]
    js_inline = ""
    for base in (BASE_DIR, Path(os.getcwd())):
        p = base / "templates" / "app.js"
        if p.is_file():
            js_inline = p.read_text(encoding="utf-8")
            break
    html = "<!DOCTYPE html><html lang=\"zh-CN\"><head><meta charset=\"UTF-8\"/><meta name=\"viewport\" content=\"width=device-width,initial-scale=1\"/><title>局域网传输</title><style>" + css + "</style></head><body>" + "".join(body_parts) + "<script defer>" + js_inline + "</script></body></html>"
    r = Response(html.encode("utf-8"), mimetype="text/html")
    r.headers["Content-Type"] = "text/html; charset=utf-8"
    r.headers["Permissions-Policy"] = "unload=(self)"
    return r


@app.route("/upload", methods=["POST"])
def upload_file():
    if "file" not in request.files:
        return jsonify({"ok": False, "error": "未选择文件"}), 400
    f = request.files["file"]
    if f.filename == "":
        return jsonify({"ok": False, "error": "未选择文件"}), 400
    safe_name = f.filename or "unnamed"
    if "/" in safe_name or "\\" in safe_name:
        safe_name = "unnamed"
    stem = Path(safe_name).stem
    ext = Path(safe_name).suffix
    unique = f"{stem}_{uuid.uuid4().hex[:8]}{ext}"
    path = UPLOAD_FOLDER / unique
    f.save(str(path))
    return jsonify({"ok": True, "filename": unique, "original": f.filename})


# 常见图片扩展名（小写）
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".svg", ".ico"}


def _is_image_filename(name):
    return Path(name).suffix.lower() in IMAGE_EXTENSIONS


@app.route("/preview/<path:filename>")
def preview_file(filename):
    """用于页面内展示图片（缩略图），仅允许图片类型"""
    if ".." in filename or filename.startswith("/"):
        return "Invalid path", 400
    if not _is_image_filename(filename):
        return "Not an image", 404
    path = UPLOAD_FOLDER / filename
    if not path.is_file():
        return "Not found", 404
    return send_from_directory(UPLOAD_FOLDER, filename, as_attachment=False)


@app.route("/download/<path:filename>")
def download_file(filename):
    if ".." in filename or filename.startswith("/"):
        return "Invalid path", 400
    path = UPLOAD_FOLDER / filename
    if not path.is_file():
        return "Not found", 404
    return send_from_directory(UPLOAD_FOLDER, filename, as_attachment=True)


@app.route("/files", methods=["GET"])
def list_files():
    files = []
    for p in UPLOAD_FOLDER.iterdir():
        if p.is_file():
            files.append({
                "name": p.name,
                "size": p.stat().st_size,
                "is_image": _is_image_filename(p.name),
            })
    files.sort(key=lambda x: x["name"])
    return jsonify({"ok": True, "files": files})


@app.route("/text", methods=["POST"])
def receive_text():
    data = request.get_json(silent=True) or {}
    text = data.get("text", request.form.get("text", ""))
    if not text:
        return jsonify({"ok": False, "error": "文本为空"}), 400
    text_messages.append({"id": len(text_messages), "text": text[: 10 * 1024]})
    return jsonify({"ok": True, "id": len(text_messages) - 1})


@app.route("/text/list", methods=["GET"])
def list_text():
    return jsonify({"ok": True, "messages": text_messages})


@app.route("/text/<int:msg_id>", methods=["GET"])
def get_text(msg_id):
    if msg_id < 0 or msg_id >= len(text_messages):
        return jsonify({"ok": False, "error": "Not found"}), 404
    return jsonify({"ok": True, "text": text_messages[msg_id]["text"]})


def run_server(host="0.0.0.0", port=8765):
    app.run(host=host, port=port, threaded=True, use_reloader=False)


if __name__ == "__main__":
    port = 8765
    ip = get_local_ip()
    print(f"服务地址: http://{ip}:{port}")
    run_server(port=port)
