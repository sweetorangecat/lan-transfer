# -*- mode: python ; coding: utf-8 -*-
# PyInstaller 打包配置：局域网文件与文本传输
# macOS：打 .app 包（带图标、无终端）；Windows：单文件 exe；上传目录 Mac/Windows 路径不同

import sys
import os
from pathlib import Path
from PyInstaller.utils.hooks import collect_all, collect_submodules

block_cipher = None

# 图标：使用 spec 所在目录的绝对路径，确保打包时一定能找到
_spec_dir = os.path.abspath(os.curdir)
_exe_icon = 'icon.icns' if sys.platform == 'darwin' else 'icon.ico'
_exe_icon = os.path.join(_spec_dir, _exe_icon)
if not os.path.isfile(_exe_icon):
    _exe_icon = None

# 确保 PyInstaller 能找到 qrcode 所在目录（分析时），并把整包当数据打进
_datas_extra = []
try:
    import qrcode as _qr
    _qr_root = str(Path(_qr.__file__).resolve().parent.parent)
    _pathex = [_qr_root]
    _qrcode_pkg_dir = str(Path(_qr.__file__).resolve().parent)
    # 整包目录按 (src, dest) 加入，避免 Tree 返回格式与 Analysis.datas 不兼容
    _datas_extra = [(_qrcode_pkg_dir, 'qrcode')]
except Exception:
    _pathex = []
    _datas_extra = []

datas_qrcode, binaries_qrcode, hiddenimports_qrcode = collect_all('qrcode')
datas_pil, binaries_pil, hiddenimports_pil = collect_all('PIL')

# 显式收集 qrcode 全部子模块，避免漏打
_qrcode_submodules = list(collect_submodules('qrcode'))

a = Analysis(
    ['main.py'],
    pathex=_pathex,
    binaries=list(binaries_qrcode) + list(binaries_pil),
    datas=[
        ('icon.png', '.'),
        ('server.py', '.'),
        ('templates', 'templates'),
        ('templates/index.html', 'templates'),
    ] + _datas_extra + list(datas_qrcode) + list(datas_pil),
    hiddenimports=[
        'qrcode',
        'qrcode.constants',
        'qrcode.util',
        'qrcode.image',
        'qrcode.image.pil',
        'flask',
        'werkzeug',
        'jinja2',
        'PIL',
        'PIL.Image',
        'PIL.ImageTk',
        'PIL._tkinter_finder',
        'json',
    ] + _qrcode_submodules + list(hiddenimports_qrcode) + list(hiddenimports_pil),
    hookspath=[os.path.abspath(os.curdir)],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=True,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

if sys.platform == 'darwin':
    # macOS：.app 包，带图标、不弹终端；上传目录在 ~/Library/Application Support/LanTransfer/uploads
    from PyInstaller.building.api import COLLECT
    from PyInstaller.building.osx import BUNDLE
    exe = EXE(
        pyz,
        a.scripts,
        [],
        exclude_binaries=True,
        name='局域网文件与文本传输',
        debug=False,
        bootloader_ignore_signals=False,
        strip=False,
        upx=True,
        upx_exclude=[],
        console=False,
        disable_windowed_traceback=False,
        argv_emulation=True,
        target_arch=None,
        codesign_identity=None,
        entitlements_file=None,
        icon=_exe_icon,
    )
    coll = COLLECT(
        exe,
        a.binaries,
        a.datas,
        strip=False,
        upx=True,
        upx_exclude=[],
        name='局域网文件与文本传输',
    )
    app = BUNDLE(
        coll,
        name='局域网文件与文本传输.app',
        icon=_exe_icon or os.path.join(_spec_dir, 'icon.icns'),
        bundle_identifier='com.lantransfer.app',
        info_plist={
            'NSHighResolutionCapable': True,
            'LSEnvironment': {'PYTHONUTF8': '1'},
        },
    )
else:
    # Windows：单文件 exe，带图标、无控制台；上传目录在 exe 同目录 LanTransfer_uploads
    exe = EXE(
        pyz,
        a.scripts,
        a.binaries,
        a.datas,
        [],
        name='局域网文件与文本传输',
        debug=False,
        bootloader_ignore_signals=False,
        strip=False,
        upx=True,
        upx_exclude=[],
        runtime_tmpdir=None,
        console=False,
        disable_windowed_traceback=False,
        argv_emulation=False,
        target_arch=None,
        codesign_identity=None,
        entitlements_file=None,
        icon=_exe_icon,
    )
