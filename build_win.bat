@echo off
chcp 65001 >nul
REM 在 Windows 上打包：生成 .exe 可执行文件
REM 使用：build_win.bat
REM 需要先安装：pip install pyinstaller

cd /d "%~dp0"

where pyinstaller >nul 2>nul
if errorlevel 1 (
  echo 请先安装 PyInstaller: pip install pyinstaller
  exit /b 1
)

if not exist icon.png (
  python make_icon.py
)
if not exist icon.ico (
  python make_icon.py
)

if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

pyinstaller --clean -y lan_transfer.spec

echo.
echo 打包完成。可执行文件在：
echo   dist\局域网文件与文本传输.exe
echo 可将 dist 文件夹整体复制到其他 Windows 电脑运行。
pause
