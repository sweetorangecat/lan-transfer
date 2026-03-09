#!/usr/bin/env bash
# 在 macOS 上打包：生成 .app 包（带图标、无终端）
# 使用：./build_mac.sh
# 需要先安装：pip install pyinstaller

set -e
cd "$(dirname "$0")"

if ! command -v pyinstaller &>/dev/null; then
  echo "请先安装 PyInstaller: pip install pyinstaller"
  exit 1
fi

# 若没有图标可先生成（macOS 会生成 icon.icns，供打包用）
if [ ! -f icon.png ] || [ ! -f icon.icns ]; then
  python make_icon.py || true
fi

rm -rf build dist
pyinstaller --clean -y lan_transfer.spec

# 只保留 .app，删除 PyInstaller 多出来的同名文件夹（和别的 Mac 应用一样只有一个包）
rm -rf "dist/局域网文件与文本传输"

# 整包赋予所有用户可读、可执行（便于分发给其他用户或拷到其他 Mac）
APPNAME="局域网文件与文本传输"
chmod -R a+rX "dist/${APPNAME}.app"

echo ""
echo "打包完成。只有一个包："
echo "  dist/局域网文件与文本传输.app"
echo ""
echo "使用方式：将 .app 拖到「应用程序」或任意位置，双击即可运行。"
echo "上传文件保存在用户目录：~/Library/Application Support/LanTransfer/uploads"
echo "（点击「打开上传文件夹」即可打开，无需放在 .app 里）"
