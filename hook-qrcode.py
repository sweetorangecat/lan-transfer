# PyInstaller hook：强制收集 qrcode 及其所有子模块
from PyInstaller.utils.hooks import collect_submodules

hiddenimports = ['qrcode'] + collect_submodules('qrcode')
