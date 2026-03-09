# 打包为 Mac / Windows 可执行文件

本项目可用 **PyInstaller** 打成单文件可执行程序，分别在 **macOS** 和 **Windows** 上打包即可得到对应平台的可执行文件。

## 环境准备

1. 安装运行依赖（若未装）：
   ```bash
   pip install -r requirements.txt
   ```
2. 安装打包依赖：
   ```bash
   pip install -r requirements-build.txt
   ```
3. **图标（Windows / Mac 都需要）**  
   - 运行 `python make_icon.py` 会生成：  
     - `icon.png`、`icon.ico`（**Windows 打包用**）  
     - 在 **macOS** 上还会生成 `icon.icns`（**Mac 打包用**）  
   - 使用 `build_win.bat` / `build_mac.sh` 时，若缺少对应图标会自动先执行 `make_icon.py`，打出来的包会带图标。

## macOS 打包

在 **Mac** 上执行：

```bash
chmod +x build_mac.sh
./build_mac.sh
```

完成后在 `dist/` 下**只有一个包**：**局域网文件与文本传输.app**（和别的 Mac 应用一样，不会多一个文件夹）。

**使用方式**：把 **局域网文件与文本传输.app** 拖到「应用程序」或桌面等任意位置，双击运行即可。  
**上传文件**：保存在**用户目录**下 `~/Library/Application Support/LanTransfer/uploads`，不在 .app 里；点「打开上传文件夹」即可打开，和系统其他应用一致。

## Windows 打包

在 **Windows** 上执行：

```bash
build_win.bat
```

或 PowerShell：

```powershell
.\build_win.bat
```

完成后在 `dist\` 下会得到 **局域网文件与文本传输.exe**（带图标，无黑窗口）。  
「打开上传文件夹」会打开 **exe 所在目录下的 LanTransfer_uploads** 文件夹。

## 跨平台说明

- **Mac 可执行文件** 只能在 macOS 上运行，需在 Mac 上执行 `build_mac.sh` 生成。
- **Windows 可执行文件** 只能在 Windows 上运行，需在 Windows 上执行 `build_win.bat` 生成。
- 无法在 Mac 上直接打出 Windows 的 .exe，反之亦然；若需两个平台的可执行文件，需分别在对应系统上各打包一次。

## 手动打包（可选）

若不用脚本，可直接用 PyInstaller：

```bash
# 安装
pip install pyinstaller

# 打包（在项目根目录执行）
pyinstaller --clean -y lan_transfer.spec
```

生成文件在 `dist/` 目录下。
